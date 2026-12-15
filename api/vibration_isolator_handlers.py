"""
Обработчики (роуты) приложения vibration_isolator.

Адреса:
  GET  /                                   — «Плитка»: каталог + поиск по названию (ORM)
  GET  /filter                             — фильтр по жёсткости (ORM)
  GET  /feed                               — «Лента»: открывает последний просмотренный / первый виброизолятор
  GET  /vibration_isolator/{id}            — карточка в ленте (получение по id через курсор, сырой SQL)
  POST /vibration_isolator/{id}/like       — поставить / снять лайк (ORM)
  POST /vibration_isolator/{id}/delete     — мягкое удаление (курсор, сырой SQL UPDATE)
  GET  /add                                — страница «Добавить»
  POST /add                                — сохранение нового виброизолятора в БД (ORM)

Показываются только опубликованные записи (status = 'published');
удалённые (status = 'deleted') физически остаются в таблице, но не выводятся.
Текущий пользователь — константа из функции-singleton (core/vibration_isolator_current_user.py).
"""
from fastapi import APIRouter, Request, Depends, Form, File, UploadFile, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy import select, text, func
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from core.vibration_isolator_current_user import get_vibration_isolator_current_user
from models.vibration_isolator import (
    VibrationIsolator,
    VIBRATION_ISOLATOR_STATUS_PUBLISHED,
    vibration_isolator_file_url,
)
from models.like import Like
from modules.vibration_isolator.dto import VibrationIsolatorCreateDto, VibrationIsolatorPublishDto
from modules.vibration_isolator.services.vibration_isolator_service import VibrationIsolatorService
from modules.vibration_isolator.vibration_isolator_module import get_vibration_isolator_service
from pydantic import ValidationError

vibration_isolator_router = APIRouter()
vibration_isolator_templates = Jinja2Templates(directory="templates")

# Текущий пользователь (лайки, удаление) — из функции-singleton
VIBRATION_ISOLATOR_USER_ID = get_vibration_isolator_current_user().id


# ---------------------------------------------------------------------------
# vibration_isolator: Вспомогательные функции
# ---------------------------------------------------------------------------
async def get_vibration_isolator_likes_info(db: AsyncSession):
    """
    Возвращает:
      likes_count — {vibration_isolator_id: количество лайков}
      liked_ids   — множество id, которые лайкнул текущий пользователь
    Оба значения получаются двумя запросами сразу для всех карточек.
    """
    count_rows = await db.execute(
        select(Like.vibration_isolator_id, func.count(Like.id))
        .group_by(Like.vibration_isolator_id)
    )
    likes_count = {row[0]: row[1] for row in count_rows.all()}

    liked_rows = await db.execute(
        select(Like.vibration_isolator_id).where(Like.user_id == VIBRATION_ISOLATOR_USER_ID)
    )
    liked_ids = {row[0] for row in liked_rows.all()}
    return likes_count, liked_ids


def vibration_isolator_safe_redirect(next_url: str) -> RedirectResponse:
    """Редирект только на внутренние адреса сайта (защита от подмены next)."""
    if not next_url or not next_url.startswith("/") or next_url.startswith("//"):
        next_url = "/"
    return RedirectResponse(url=next_url, status_code=303)


# ---------------------------------------------------------------------------
# vibration_isolator: Плитка (каталог) + поиск — ORM
# ---------------------------------------------------------------------------
@vibration_isolator_router.get("/")
async def get_vibration_isolator_catalog(request: Request, search: str = "", db: AsyncSession = Depends(get_db)):
    stmt = select(VibrationIsolator).where(VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_PUBLISHED)
    if search:
        # ilike — регистронезависимый поиск по части названия (PostgreSQL)
        stmt = stmt.where(VibrationIsolator.title.ilike(f"%{search}%"))
    stmt = stmt.order_by(VibrationIsolator.id)

    result = await db.execute(stmt)
    vibration_isolators = result.scalars().all()  # список объектов VibrationIsolator

    likes_count, liked_ids = await get_vibration_isolator_likes_info(db)

    return vibration_isolator_templates.TemplateResponse(
        request=request,
        name="vibration_isolator_index.html",
        context={
            "title": "Виброизоляция",
            "vibration_isolators": vibration_isolators,
            "search": search,
            "likes_count": likes_count,
            "liked_ids": liked_ids,
        },
    )


# ---------------------------------------------------------------------------
# vibration_isolator: Фильтр по жёсткости — ORM
# ---------------------------------------------------------------------------
@vibration_isolator_router.get("/filter")
async def filter_vibration_isolators(
    request: Request,
    min_stiffness: int = 20,
    max_stiffness: int = 80,
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(VibrationIsolator)
        .where(VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_PUBLISHED)
        .where(VibrationIsolator.stiffness.between(min_stiffness, max_stiffness))
        .order_by(VibrationIsolator.id)
    )
    result = await db.execute(stmt)
    vibration_isolators = result.scalars().all()
    likes_count, liked_ids = await get_vibration_isolator_likes_info(db)

    return vibration_isolator_templates.TemplateResponse(
        request=request,
        name="vibration_isolator_filter.html",
        context={
            "vibration_isolators": vibration_isolators,
            "min_stiffness": min_stiffness,
            "max_stiffness": max_stiffness,
            "likes_count": likes_count,
            "liked_ids": liked_ids,
        },
    )


# ---------------------------------------------------------------------------
# vibration_isolator: Лента
# ---------------------------------------------------------------------------
@vibration_isolator_router.get("/feed")
async def get_vibration_isolator_feed(request: Request, db: AsyncSession = Depends(get_db)):
    """
    Открывает ленту: последнюю просмотренную карточку (запоминается в cookie),
    если её нет или она удалена — первую по порядку.
    """
    ids_result = await db.execute(
        select(VibrationIsolator.id)
        .where(VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_PUBLISHED)
        .order_by(VibrationIsolator.id)
    )
    active_ids = [row[0] for row in ids_result.all()]
    if not active_ids:
        return RedirectResponse(url="/", status_code=303)

    last_id = request.cookies.get("last_vibration_isolator_id")
    if last_id and last_id.isdigit() and int(last_id) in active_ids:
        return RedirectResponse(url=f"/vibration_isolator/{last_id}", status_code=303)
    return RedirectResponse(url=f"/vibration_isolator/{active_ids[0]}", status_code=303)


@vibration_isolator_router.get("/vibration_isolator/{vibration_isolator_id}")
async def get_vibration_isolator_detail(
    request: Request, vibration_isolator_id: int, db: AsyncSession = Depends(get_db)
):
    # Получение записи по id через курсор (сырой SQL)
    row = (
        await db.execute(
            text("""
                SELECT id, title, stiffness, freq, description, image, video
                FROM vibration_isolators
                WHERE id = :id AND status = 'published'
            """),
            {"id": vibration_isolator_id},
        )
    ).mappings().fetchone()  # fetchone() — одна строка или None

    if row is None:
        return vibration_isolator_templates.TemplateResponse(
            request=request,
            name="vibration_isolator_404.html",
            context={"message": "Виброизолятор не найден"},
            status_code=404,
        )

    # Имена файлов из БД → полные адреса в MinIO
    row = {**row, "image_url": vibration_isolator_file_url(row["image"]),
           "video_url": vibration_isolator_file_url(row["video"])}

    # Дополнительные поля услуги: атрибуты и их значения (вертикальная таблица)
    attributes = (
        await db.execute(
            text("""
                SELECT a.name, a.unit, v.value
                FROM vibration_isolator_attribute_values v
                JOIN vibration_isolator_attributes a ON a.id = v.attribute_id
                WHERE v.vibration_isolator_id = :id
                ORDER BY a.id
            """),
            {"id": vibration_isolator_id},
        )
    ).mappings().all()

    # id следующей карточки для кнопки «Далее» (по кругу)
    ids_result = await db.execute(
        select(VibrationIsolator.id)
        .where(VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_PUBLISHED)
        .order_by(VibrationIsolator.id)
    )
    active_ids = [r[0] for r in ids_result.all()]
    pos = active_ids.index(vibration_isolator_id)
    next_id = active_ids[(pos + 1) % len(active_ids)]

    likes_count, liked_ids = await get_vibration_isolator_likes_info(db)

    response = vibration_isolator_templates.TemplateResponse(
        request=request,
        name="vibration_isolator_feed.html",
        context={
            "vibration_isolator": row,
            "attributes": attributes,
            "next_id": next_id,
            "position": pos + 1,
            "total": len(active_ids),
            "likes_count": likes_count.get(vibration_isolator_id, 0),
            "is_liked": vibration_isolator_id in liked_ids,
        },
    )
    # Запоминаем последнюю просмотренную карточку для кнопки «Лента»
    response.set_cookie("last_vibration_isolator_id", str(vibration_isolator_id))
    return response


# ---------------------------------------------------------------------------
# vibration_isolator: Лайк — ORM
# ---------------------------------------------------------------------------
@vibration_isolator_router.post("/vibration_isolator/{vibration_isolator_id}/like")
async def like_vibration_isolator(
    vibration_isolator_id: int,
    user_id: int = Form(...),
    next: str = Form("/"),
    db: AsyncSession = Depends(get_db),
):
    # Есть ли уже лайк этого пользователя на этот виброизолятор
    stmt = select(Like).where(
        Like.user_id == user_id,
        Like.vibration_isolator_id == vibration_isolator_id,
    )
    existing_like = (await db.execute(stmt)).scalar_one_or_none()

    if existing_like:
        await db.delete(existing_like)          # лайк был — снимаем
    else:
        db.add(Like(user_id=user_id, vibration_isolator_id=vibration_isolator_id))  # ставим

    await db.commit()
    # Возвращаем пользователя туда, откуда он нажал (Плитка / Фильтр / Лента)
    return vibration_isolator_safe_redirect(next)


# ---------------------------------------------------------------------------
# vibration_isolator: Мягкое удаление — курсор (сырой SQL)
# ---------------------------------------------------------------------------
@vibration_isolator_router.post("/vibration_isolator/{vibration_isolator_id}/delete")
async def delete_vibration_isolator(
    vibration_isolator_id: int,
    next: str = Form("/"),
    db: AsyncSession = Depends(get_db),
):
    # Не DELETE, а UPDATE флага: запись остаётся в таблице, но больше не показывается
    await db.execute(
        text("""
            UPDATE vibration_isolators
            SET status = 'deleted'
            WHERE id = :id AND creator_id = :user_id
        """),
        {"id": vibration_isolator_id, "user_id": VIBRATION_ISOLATOR_USER_ID},
    )
    await db.commit()
    return vibration_isolator_safe_redirect(next)


# ---------------------------------------------------------------------------
# vibration_isolator: Добавление — ORM
# ---------------------------------------------------------------------------
@vibration_isolator_router.get("/add")
async def get_vibration_isolator_add_page(
    request: Request,
    service: VibrationIsolatorService = Depends(get_vibration_isolator_service),
):
    """Шаг 1 (черновика нет): название, фото, видео + «Далее».
    Шаг 2 (черновик есть): страница с заполненными полями + описание, 2 поля по теме + «Опубликовать»."""
    return await vibration_isolator_render_add(request, service)


async def vibration_isolator_render_add(request: Request, service: VibrationIsolatorService,
                                        error: str | None = None, status_code: int = 200):
    user = get_vibration_isolator_current_user()
    try:
        draft = await service.get_draft(user)
    except HTTPException:
        draft = None
    return vibration_isolator_templates.TemplateResponse(
        request=request, name="vibration_isolator_add.html",
        context={"title": "Добавить виброизолятор", "draft": draft, "error": error},
        status_code=status_code,
    )


def vibration_isolator_error_text(error) -> str:
    if isinstance(error, HTTPException):
        return error.detail
    return error.errors()[0]["msg"].removeprefix("Value error, ")


@vibration_isolator_router.post("/add")
async def add_vibration_isolator(
    request: Request,
    title: str = Form(...),                 # шаг «Далее»: название
    photo: UploadFile | None = File(None),  # + фото
    video: UploadFile | None = File(None),  # + видео
    service: VibrationIsolatorService = Depends(get_vibration_isolator_service),
):
    """Кнопка «Далее» — создаётся черновик (та же бизнес-логика, что в REST API)."""
    try:
        await service.create_draft(get_vibration_isolator_current_user(),
                                   VibrationIsolatorCreateDto(title=title), photo, video)
    except (ValidationError, HTTPException) as error:
        return await vibration_isolator_render_add(request, service, vibration_isolator_error_text(error), 400)
    return RedirectResponse(url="/add", status_code=303)   # открываем шаг 2


@vibration_isolator_router.post("/add/publish")
async def publish_vibration_isolator_page(
    request: Request,
    draft_id: int = Form(...),
    description: str = Form(""),            # шаг «Опубликовать»: описание (необязательно)
    stiffness: str = Form(...),             # + жёсткость
    freq: str = Form(...),                  # + частота
    service: VibrationIsolatorService = Depends(get_vibration_isolator_service),
):
    """Кнопка «Опубликовать» — черновик становится опубликованным."""
    try:
        dto = VibrationIsolatorPublishDto(description=description or None, stiffness=stiffness, freq=freq)
        await service.publish(draft_id, get_vibration_isolator_current_user(), dto)
    except (ValidationError, HTTPException) as error:
        return await vibration_isolator_render_add(request, service, vibration_isolator_error_text(error), 400)
    return RedirectResponse(url=f"/vibration_isolator/{draft_id}", status_code=303)

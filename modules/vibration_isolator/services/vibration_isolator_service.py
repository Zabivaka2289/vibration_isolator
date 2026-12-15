"""
vibration_isolator: сервис домена услуг — вся бизнес-логика ЛР-3.

Двухшаговое добавление (как страница «Добавить»):
  шаг 1  POST  «Далее»         — название + фото + видео → черновик (created_at = сейчас)
  шаг 2  PUT   «Опубликовать»  — описание + жёсткость + частота → published (formed_at = сейчас)

Статусы и переходы:  draft (черновик) ──PUT publish──▶ published ──DELETE──▶ deleted
                       └─────────────────────DELETE─────────────────────────▶ deleted
  • У создателя два разных метода: опубликовать и удалить. Вернуть в черновик нельзя.
  • У пользователя не более ОДНОГО черновика: если он уже есть, «Далее» → 409.
  • Удалённые (deleted) записи на клиент не передаются (404).
  • Публиковать и удалять можно только СВОИ услуги (иначе 403).
  • Системные поля (id, status, creator_id) вычисляются здесь, с клиента не принимаются.
  • ЛР-4: пользователь берётся из СЕССИИ (кука → Redis → users), а не из запроса клиента.
    Создатель (creator_id) при «Далее» подставляется автоматически.
    Список и лента доступны гостю (user = None): is_mine = 0, is_liked = 0.
    Лента без параметров — первая карточка (точка входа), ?id=N&next=true — следующая.
"""
from sqlalchemy import func

from fastapi import HTTPException, UploadFile, status

from models.user import User
from models.vibration_isolator import (
    VibrationIsolator,
    VIBRATION_ISOLATOR_STATUS_DRAFT,
    VIBRATION_ISOLATOR_STATUS_PUBLISHED,
    VIBRATION_ISOLATOR_STATUS_DELETED,
)
from modules.vibration_isolator.dto import (
    VibrationIsolatorCreateDto,
    VibrationIsolatorPublishDto,
    VibrationIsolatorFiltersDto,
    VibrationIsolatorListItemDto,
    VibrationIsolatorFeedItemDto,
    VibrationIsolatorDraftDto,
    VibrationIsolatorLikeResultDto,
)
from modules.vibration_isolator.repositories.vibration_isolator_repository import VibrationIsolatorRepository
from modules.vibration_isolator.services.vibration_isolator_minio_service import (
    VibrationIsolatorMinioService,
    VIBRATION_ISOLATOR_IMAGE_TYPES,
    VIBRATION_ISOLATOR_VIDEO_TYPES,
)

VIBRATION_ISOLATOR_MAX_IMAGE = 5 * 1024 * 1024     # 5 МБ
VIBRATION_ISOLATOR_MAX_VIDEO = 50 * 1024 * 1024    # 50 МБ — «короткое видео»


class VibrationIsolatorService:
    def __init__(self, repository: VibrationIsolatorRepository, minio: VibrationIsolatorMinioService):
        self.repository = repository
        self.minio = minio

    # ---------- вспомогательное ----------
    async def _feed_item(self, item: VibrationIsolator, user: User | None):
        return VibrationIsolatorFeedItemDto(
            **VibrationIsolatorDraftDto.model_validate(item).model_dump(exclude={"status"}),
            likes=await self.repository.count_likes(item.id),
            is_liked=int(user is not None and await self.repository.is_liked(user.id, item.id)),
            is_mine=int(user is not None and item.creator_id == user.id),
            attributes=await self.repository.find_attributes(item.id),
        )

    async def _own_not_deleted(self, vibration_isolator_id: int, user: User):
        item = await self.repository.find_by_id(vibration_isolator_id)
        if item is None or item.status == VIBRATION_ISOLATOR_STATUS_DELETED:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"Виброизолятор с ID {vibration_isolator_id} не найден")
        if item.creator_id != user.id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Можно изменять только свои виброизоляторы")
        return item

    async def _read_file(self, file: UploadFile | None, allowed: dict, max_size: int, what: str):
        if file is None or not file.filename:   # «Далее»: фото и видео обязательны
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{what}: обязательное поле")
        if file.content_type not in allowed:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                f"{what}: допустимые форматы — {', '.join(sorted(set(allowed.values())))}")
        data = await file.read()
        if len(data) > max_size:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{what}: файл слишком большой")
        return data, file.content_type, allowed[file.content_type]

    # ---------- 1. GET список (только опубликованные) + is_mine ----------
    async def get_list(self, filters: VibrationIsolatorFiltersDto, user: User | None):
        items = await self.repository.find_published(filters)
        return [VibrationIsolatorListItemDto(
                    **VibrationIsolatorDraftDto.model_validate(i).model_dump(exclude={"status"}),
                    is_mine=int(user is not None and i.creator_id == user.id))
                for i in items]

    # ---------- 2. GET лента (только опубликованные) + is_liked ----------
    async def get_feed(self, user: User | None,
                       vibration_isolator_id: int | None = None, next_item: bool = False):
        """Без id — первая карточка ленты.
        С id — эта карточка; с id и next=true — следующая после неё (после последней — снова первая)."""
        if vibration_isolator_id is None:
            item = await self.repository.find_published_first()
        elif next_item:
            item = (await self.repository.find_published_after(vibration_isolator_id)
                    or await self.repository.find_published_first())
        else:
            item = await self.repository.find_published_by_id(vibration_isolator_id)
        if item is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "В ленте нет опубликованных виброизоляторов"
                                if vibration_isolator_id is None else
                                f"Виброизолятор с ID {vibration_isolator_id} не найден в ленте")
        return await self._feed_item(item, user)

    # ---------- 3. GET черновик (id не указывается) ----------
    async def get_draft(self, user: User) -> VibrationIsolatorDraftDto:
        draft = await self.repository.find_draft(user.id)
        if draft is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "У пользователя нет черновика")
        return VibrationIsolatorDraftDto.model_validate(draft)

    # ---------- 4. POST «Далее»: название + фото + видео → черновик ----------
    async def create_draft(self, user: User, dto: VibrationIsolatorCreateDto,
                           image: UploadFile | None, video: UploadFile | None) -> VibrationIsolatorDraftDto:
        if await self.repository.find_draft(user.id) is not None:
            raise HTTPException(status.HTTP_409_CONFLICT,
                                "У пользователя уже есть черновик — опубликуйте его (GET /draft, PUT /{id}/publish)")
        image_file = await self._read_file(image, VIBRATION_ISOLATOR_IMAGE_TYPES, VIBRATION_ISOLATOR_MAX_IMAGE, "Фото")
        video_file = await self._read_file(video, VIBRATION_ISOLATOR_VIDEO_TYPES, VIBRATION_ISOLATOR_MAX_VIDEO, "Видео")

        data = dto.model_dump()
        data["image"] = await self.minio.upload(image_file[0], image_file[1], "image", image_file[2])
        data["video"] = await self.minio.upload(video_file[0], video_file[1], "video", video_file[2])

        # Системные поля задаёт бэкенд (created_at — по умолчанию в БД)
        item = await self.repository.create({**data, "status": VIBRATION_ISOLATOR_STATUS_DRAFT,
                                              "creator_id": user.id})
        return VibrationIsolatorDraftDto.model_validate(item)

    # ---------- 5. PUT «Опубликовать»: описание + 2 поля по теме, draft → published ----------
    async def publish(self, vibration_isolator_id: int, user: User,
                      dto: VibrationIsolatorPublishDto) -> VibrationIsolatorDraftDto:
        item = await self._own_not_deleted(vibration_isolator_id, user)
        if item.status != VIBRATION_ISOLATOR_STATUS_DRAFT:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Опубликовать можно только черновик")
        item = await self.repository.update(item.id, {
            **dto.model_dump(),
            "status": VIBRATION_ISOLATOR_STATUS_PUBLISHED,
            "formed_at": func.now(),              # дата формирования — время БД, как у created_at
        })
        return VibrationIsolatorDraftDto.model_validate(item)

    # ---------- 6. DELETE мягкое удаление (только своё) ----------
    async def delete(self, vibration_isolator_id: int, user: User) -> None:
        item = await self._own_not_deleted(vibration_isolator_id, user)
        await self.repository.update(item.id, {"status": VIBRATION_ISOLATOR_STATUS_DELETED})

    # ---------- 7. POST лайк 0/1 ----------
    async def like(self, vibration_isolator_id: int, user: User, value: int):
        item = await self.repository.find_published_by_id(vibration_isolator_id)
        if item is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"Виброизолятор с ID {vibration_isolator_id} не найден")
        liked = await self.repository.is_liked(user.id, item.id)
        if value == 1 and not liked:
            await self.repository.add_like(user.id, item.id)
        elif value == 0 and liked:
            await self.repository.remove_like(user.id, item.id)
        return VibrationIsolatorLikeResultDto(
            vibration_isolator_id=item.id,
            is_liked=value,
            likes=await self.repository.count_likes(item.id),
        )

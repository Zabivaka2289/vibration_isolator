"""
vibration_isolator: контроллер ДОМЕНА УСЛУГ — /api/vibration_isolators (7 методов ЛР-3).

  1. GET    /api/vibration_isolators                     — список опубликованных + фильтры, признак is_mine 0/1
  2. GET    /api/vibration_isolators/feed                — лента: первая карточка (без id), признак is_liked 0/1
            /api/vibration_isolators/feed?id=1&next=true — лента: следующая карточка после id = 1
  3. GET    /api/vibration_isolators/draft               — черновик текущего пользователя (id не указывается)
  4. POST   /api/vibration_isolators                     — «Далее»: title + файлы image и video (form-data) → черновик
  5. PUT    /api/vibration_isolators/{id}/publish        — «Опубликовать»: {description, stiffness, freq} → published
  6. DELETE /api/vibration_isolators/{id}                — мягкое удаление (только своя услуга), 204
  7. POST   /api/vibration_isolators/{id}/like           — лайк: {"like": 1} ставит, {"like": 0} отменяет

ЛР-4 — авторизация через сессию (кука vibration_isolator_session_id → Redis):
  • 1, 2 (чтение) — доступны ГОСТЮ без куки; с кукой is_mine / is_liked считаются для пользователя.
    В Swagger без замка.
  • 3–7 (методы СОЗДАТЕЛЯ) — только с кукой, иначе 401. В Swagger с замком 🔒.
  • Создатель услуги (creator_id) подставляется из сессии автоматически.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from modules.vibration_isolator.dto import (
    VibrationIsolatorCreateDto,
    VibrationIsolatorPublishDto,
    VibrationIsolatorFiltersDto,
    VibrationIsolatorLikeDto,
    VibrationIsolatorListItemDto,
    VibrationIsolatorFeedItemDto,
    VibrationIsolatorDraftDto,
    VibrationIsolatorLikeResultDto,
)
from modules.vibration_isolator.services.vibration_isolator_service import VibrationIsolatorService
from modules.vibration_isolator.vibration_isolator_module import get_vibration_isolator_service
from modules.vibration_isolator_auth.vibration_isolator_session_guard import (
    VibrationIsolatorCurrentUser,
    VibrationIsolatorOptionalUser,
)

vibration_isolator_api_router = APIRouter(prefix="/vibration_isolators", tags=["Домен услуг: vibration_isolators"])

VibrationIsolatorServiceDep = Annotated[VibrationIsolatorService, Depends(get_vibration_isolator_service)]
VibrationIsolatorUserDep = VibrationIsolatorCurrentUser      # создатель: только с кукой (иначе 401)
VibrationIsolatorGuestDep = VibrationIsolatorOptionalUser    # гость или пользователь

# Ответы, общие для методов создателя (показываются в Swagger)
VIBRATION_ISOLATOR_AUTH_RESPONSES = {
    401: {"description": "Не авторизован: нет куки сессии или сессия истекла"},
    403: {"description": "Чужая услуга — изменять можно только свои"},
    404: {"description": "Услуга не найдена"},
}


# 1. Список
@vibration_isolator_api_router.get("", response_model=list[VibrationIsolatorListItemDto],
                                   summary="Список опубликованных виброизоляторов с фильтрацией",
                                   description="Доступно без авторизации. Только status = published. "
                                               "Фильтры: search (по названию), min_stiffness / max_stiffness — жёсткость от и до. "
                                               "is_mine = 1, если услугу создал текущий пользователь (у гостя всегда 0).")
async def get_vibration_isolators(filters: Annotated[VibrationIsolatorFiltersDto, Query()],
                                  service: VibrationIsolatorServiceDep, user: VibrationIsolatorGuestDep):
    return await service.get_list(filters, user)


# 2. Лента
@vibration_isolator_api_router.get("/feed", response_model=VibrationIsolatorFeedItemDto,
                                   summary="Лента: без id — первая карточка; ?id=N&next=true — следующая после N",
                                   description="Доступно без авторизации. Только опубликованные. "
                                               "likes — всего лайков; is_liked = 1 — я лайкнул, is_mine = 1 — моя карточка "
                                               "(у гостя оба 0). После последней карточки — снова первая.")
async def get_vibration_isolator_feed(service: VibrationIsolatorServiceDep, user: VibrationIsolatorGuestDep,
                                      id: int | None = None, next: bool = False):
    return await service.get_feed(user, id, next)


# 3. Черновик
@vibration_isolator_api_router.get("/draft", response_model=VibrationIsolatorDraftDto,
                                   summary="Черновик текущего пользователя (id не указывается)",
                                   description="Нужна авторизация. У пользователя не более одного черновика.",
                                   responses=VIBRATION_ISOLATOR_AUTH_RESPONSES)
async def get_vibration_isolator_draft(service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.get_draft(user)


# 4. Добавление — шаг «Далее» (form-data: название + файлы)
@vibration_isolator_api_router.post("", response_model=VibrationIsolatorDraftDto, status_code=status.HTTP_201_CREATED,
                                    summary="«Далее»: название + фото + видео → черновик",
                                    description="Нужна авторизация. form-data — ровно 3 обязательных поля: title (3–100 символов), image, video. "
                                                "Файлы сохраняются в MinIO, в БД — имена файлов. "
                                                "creator_id берётся из сессии, status = draft, created_at = сейчас. "
                                                "Если черновик уже есть — 409.",
                                    responses={**VIBRATION_ISOLATOR_AUTH_RESPONSES,
                                               409: {"description": "Черновик уже есть"}})
async def create_vibration_isolator(
    service: VibrationIsolatorServiceDep,
    user: VibrationIsolatorUserDep,
    title: str = Form(..., description="Название, 3–100 символов"),
    image: UploadFile = File(..., description="Фото (png / jpg / webp)"),
    video: UploadFile = File(..., description="Видео (mp4 / webm)"),
):
    try:  # проверка названия тем же DTO (ошибки → 400)
        dto = VibrationIsolatorCreateDto(title=title)
    except ValidationError as error:
        raise RequestValidationError(error.errors())
    return await service.create_draft(user, dto, image, video)


# 5. Публикация — шаг «Опубликовать» (JSON: описание + 2 поля по теме)
@vibration_isolator_api_router.put("/{vibration_isolator_id}/publish", response_model=VibrationIsolatorDraftDto,
                                   summary="«Опубликовать»: описание, жёсткость, частота; draft → published",
                                   description="Нужна авторизация, только своя услуга в статусе draft. "
                                               "JSON: description, stiffness > 0, freq > 0. "
                                               "status = published, formed_at = сейчас. Гость → 401, чужая → 403.",
                                   responses={**VIBRATION_ISOLATOR_AUTH_RESPONSES,
                                              400: {"description": "Не черновик или ошибка валидации"}})
async def publish_vibration_isolator(vibration_isolator_id: int, dto: VibrationIsolatorPublishDto,
                                     service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.publish(vibration_isolator_id, user, dto)


# 6. Удаление (soft delete)
@vibration_isolator_api_router.delete("/{vibration_isolator_id}", status_code=status.HTTP_204_NO_CONTENT,
                                      summary="Мягкое удаление своего виброизолятора",
                                      description="Нужна авторизация. status = deleted (запись остаётся в БД).",
                                      responses=VIBRATION_ISOLATOR_AUTH_RESPONSES)
async def delete_vibration_isolator(vibration_isolator_id: int, service: VibrationIsolatorServiceDep,
                                    user: VibrationIsolatorUserDep):
    await service.delete(vibration_isolator_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 7. Лайк 0/1
@vibration_isolator_api_router.post("/{vibration_isolator_id}/like", response_model=VibrationIsolatorLikeResultDto,
                                    summary="Лайк от текущего пользователя: 1 — поставить, 0 — отменить",
                                    description="Нужна авторизация. JSON: {\"like\": 1} или {\"like\": 0}.",
                                    responses=VIBRATION_ISOLATOR_AUTH_RESPONSES)
async def like_vibration_isolator(vibration_isolator_id: int, dto: VibrationIsolatorLikeDto,
                                  service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.like(vibration_isolator_id, user, dto.like)

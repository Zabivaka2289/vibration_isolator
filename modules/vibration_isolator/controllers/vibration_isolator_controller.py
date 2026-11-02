"""
vibration_isolator: контроллер ДОМЕНА УСЛУГ — /api/vibration_isolators (7 методов ЛР-3).

  1. GET    /api/vibration_isolators                     — список опубликованных + фильтры, признак is_mine 0/1
  2. GET    /api/vibration_isolators/feed                — лента: первая карточка (без id), признак is_liked 0/1
            /api/vibration_isolators/feed?id=1&next=true — лента: следующая карточка после id = 1
  3. GET    /api/vibration_isolators/draft               — черновик текущего пользователя (id не указывается)
  4. POST   /api/vibration_isolators                     — добавление: поля + файлы image и video (form-data)
  5. PUT    /api/vibration_isolators/{id}/publish        — публикация (draft → published)
  6. DELETE /api/vibration_isolators/{id}                — мягкое удаление (только своя услуга), 204
  7. POST   /api/vibration_isolators/{id}/like           — лайк: {"like": 1} ставит, {"like": 0} отменяет

Текущий пользователь во всех методах — константа из функции-singleton
get_vibration_isolator_current_user (core/vibration_isolator_current_user.py).
"""
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from core.vibration_isolator_current_user import (
    VibrationIsolatorCurrentUser,
    get_vibration_isolator_current_user,
)
from modules.vibration_isolator.dto import (
    VibrationIsolatorCreateDto,
    VibrationIsolatorFiltersDto,
    VibrationIsolatorLikeDto,
    VibrationIsolatorListItemDto,
    VibrationIsolatorFeedItemDto,
    VibrationIsolatorDraftDto,
    VibrationIsolatorLikeResultDto,
)
from modules.vibration_isolator.services.vibration_isolator_service import VibrationIsolatorService
from modules.vibration_isolator.vibration_isolator_module import get_vibration_isolator_service

vibration_isolator_api_router = APIRouter(prefix="/vibration_isolators", tags=["Домен услуг: vibration_isolators"])

VibrationIsolatorServiceDep = Annotated[VibrationIsolatorService, Depends(get_vibration_isolator_service)]
VibrationIsolatorUserDep = Annotated[VibrationIsolatorCurrentUser, Depends(get_vibration_isolator_current_user)]


# 1. Список
@vibration_isolator_api_router.get("", response_model=list[VibrationIsolatorListItemDto],
                                   summary="Список опубликованных виброизоляторов с фильтрацией")
async def get_vibration_isolators(filters: Annotated[VibrationIsolatorFiltersDto, Query()],
                                  service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.get_list(filters, user)


# 2. Лента
@vibration_isolator_api_router.get("/feed", response_model=VibrationIsolatorFeedItemDto,
                                   summary="Лента: без id — первая карточка; ?id=N&next=true — следующая после N")
async def get_vibration_isolator_feed(service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep,
                                      id: int | None = None, next: bool = False):
    return await service.get_feed(user, id, next)


# 3. Черновик
@vibration_isolator_api_router.get("/draft", response_model=VibrationIsolatorDraftDto,
                                   summary="Черновик текущего пользователя (id не указывается)")
async def get_vibration_isolator_draft(service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.get_draft(user)


# 4. Добавление (form-data: поля + файлы)
@vibration_isolator_api_router.post("", response_model=VibrationIsolatorDraftDto, status_code=status.HTTP_201_CREATED,
                                    summary="Добавление: поля + фото + видео → черновик")
async def create_vibration_isolator(
    service: VibrationIsolatorServiceDep,
    user: VibrationIsolatorUserDep,
    title: str = Form(...),
    stiffness: str = Form(...),
    freq: str = Form(...),
    description: str = Form(""),
    image: UploadFile | None = File(None),
    video: UploadFile | None = File(None),
):
    try:  # проверка полей тем же DTO, что и везде (ошибки → 400)
        dto = VibrationIsolatorCreateDto(title=title, stiffness=stiffness, freq=freq,
                                         description=description or None)
    except ValidationError as error:
        raise RequestValidationError(error.errors())
    return await service.create_draft(user, dto, image, video)


# 5. Публикация
@vibration_isolator_api_router.put("/{vibration_isolator_id}/publish", response_model=VibrationIsolatorDraftDto,
                                   summary="Публикация черновика (draft → published)")
async def publish_vibration_isolator(vibration_isolator_id: int, service: VibrationIsolatorServiceDep,
                                     user: VibrationIsolatorUserDep):
    return await service.publish(vibration_isolator_id, user)


# 6. Удаление (soft delete)
@vibration_isolator_api_router.delete("/{vibration_isolator_id}", status_code=status.HTTP_204_NO_CONTENT,
                                      summary="Мягкое удаление своего виброизолятора")
async def delete_vibration_isolator(vibration_isolator_id: int, service: VibrationIsolatorServiceDep,
                                    user: VibrationIsolatorUserDep):
    await service.delete(vibration_isolator_id, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 7. Лайк 0/1
@vibration_isolator_api_router.post("/{vibration_isolator_id}/like", response_model=VibrationIsolatorLikeResultDto,
                                    summary="Лайк от текущего пользователя: 1 — поставить, 0 — отменить")
async def like_vibration_isolator(vibration_isolator_id: int, dto: VibrationIsolatorLikeDto,
                                  service: VibrationIsolatorServiceDep, user: VibrationIsolatorUserDep):
    return await service.like(vibration_isolator_id, user, dto.like)

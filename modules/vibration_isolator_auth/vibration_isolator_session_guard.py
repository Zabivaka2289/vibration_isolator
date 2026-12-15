"""
vibration_isolator: «guard» — аналог SessionGuard в NestJS.

В NestJS guard вешается декоратором @UseGuards(SessionGuard).
В FastAPI то же самое делает зависимость:

  VibrationIsolatorCurrentUser  — методы СОЗДАТЕЛЯ (добавить, черновик, опубликовать, удалить, лайк):
      1) достаёт куку vibration_isolator_session_id из запроса;
      2) находит сессию в Redis и пользователя в БД;
      3) нет куки / сессии → сразу 401, обработчик не вызывается.
      Использует APIKeyCookie → в Swagger у метода появляется замок 🔒 (нужна авторизация).

  VibrationIsolatorOptionalUser — методы ЧТЕНИЯ (список, лента): работают и для гостя.
      С кукой — пользователь (is_mine / is_liked считаются для него), без куки — None (гость).
      Куку читает напрямую из request.cookies, поэтому в Swagger замка у этих методов НЕТ.
"""
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import APIKeyCookie

from models.user import User
from modules.vibration_isolator_auth.vibration_isolator_auth_service import (
    VibrationIsolatorAuthService,
    get_vibration_isolator_auth_service,
)

# Имя куки с идентификатором сессии
VIBRATION_ISOLATOR_SESSION_COOKIE = "vibration_isolator_session_id"

vibration_isolator_cookie_scheme = APIKeyCookie(
    name=VIBRATION_ISOLATOR_SESSION_COOKIE, auto_error=False,
    description="Кука сессии. Выполните POST /api/vibration_isolator_users/login — браузер сохранит её сам.",
)


async def vibration_isolator_session_guard(
    session_id: str | None = Depends(vibration_isolator_cookie_scheme),
    auth: VibrationIsolatorAuthService = Depends(get_vibration_isolator_auth_service),
) -> User:
    """Аутентификация: кто ты? (401, если не вошёл)"""
    return await auth.validate_session(session_id)


async def vibration_isolator_optional_guard(
    request: Request,
    auth: VibrationIsolatorAuthService = Depends(get_vibration_isolator_auth_service),
) -> User | None:
    """Гость или пользователь — без ошибки."""
    return await auth.optional_user(request.cookies.get(VIBRATION_ISOLATOR_SESSION_COOKIE))


# Короткие типы для обработчиков
VibrationIsolatorCurrentUser = Annotated[User, Depends(vibration_isolator_session_guard)]
VibrationIsolatorOptionalUser = Annotated[User | None, Depends(vibration_isolator_optional_guard)]

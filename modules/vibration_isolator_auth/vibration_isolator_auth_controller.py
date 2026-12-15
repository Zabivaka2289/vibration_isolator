"""
vibration_isolator: контроллер ДОМЕНА ПОЛЬЗОВАТЕЛЯ — /api/vibration_isolator_users.

  8.  POST /api/vibration_isolator_users/register  — регистрация (JSON), 201
  9.  POST /api/vibration_isolator_users/login     — аутентификация: сессия в Redis + кука vibration_isolator_session_id
  10. POST /api/vibration_isolator_users/logout    — деавторизация: сессия удаляется из Redis, кука стирается (🔒)
      GET  /api/vibration_isolator_users/me        — кто я (🔒, нужна кука)
"""
from fastapi import APIRouter, Depends, Response, status

from core.config import settings
from modules.vibration_isolator_auth.vibration_isolator_auth_dto import (
    VibrationIsolatorLoginDto,
    VibrationIsolatorRegisterDto,
    VibrationIsolatorUserResponseDto,
)
from modules.vibration_isolator_auth.vibration_isolator_auth_service import (
    VibrationIsolatorAuthService,
    get_vibration_isolator_auth_service,
)
from modules.vibration_isolator_auth.vibration_isolator_session_guard import (
    VIBRATION_ISOLATOR_SESSION_COOKIE,
    VibrationIsolatorCurrentUser,
    vibration_isolator_cookie_scheme,
)

vibration_isolator_auth_router = APIRouter(prefix="/vibration_isolator_users", tags=["Домен пользователя: vibration_isolator_users"])


def vibration_isolator_set_session_cookie(response: Response, session_id: str) -> None:
    """Кука сессии:
    httponly=True  — недоступна из JavaScript (защита от XSS);
    samesite=lax   — не отправляется с чужих сайтов при POST (защита от CSRF);
    secure=False   — работаем по http на localhost (в продакшене True);
    max_age        — живёт столько же, сколько сессия в Redis."""
    response.set_cookie(
        key=VIBRATION_ISOLATOR_SESSION_COOKIE,
        value=session_id,
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=settings.VIBRATION_ISOLATOR_SESSION_TTL,
        path="/",
    )


@vibration_isolator_auth_router.post("/register", response_model=VibrationIsolatorUserResponseDto,
                                     status_code=status.HTTP_201_CREATED,
                                     summary="Регистрация",
                                     description="JSON: email, password (от 3 символов), name. Повтор email → 409.",
                                     responses={409: {"description": "Пользователь с таким email уже есть"}})
async def vibration_isolator_register(
    dto: VibrationIsolatorRegisterDto,
    auth: VibrationIsolatorAuthService = Depends(get_vibration_isolator_auth_service),
):
    return await auth.register(dto.email, dto.password, dto.name)


@vibration_isolator_auth_router.post("/login", summary="Аутентификация (вход)",
                                     description="Проверяет email и пароль, создаёт сессию в Redis "
                                                 "(vibration_isolator_session:<id> → пользователь, TTL 1 час) "
                                                 "и ставит куку vibration_isolator_session_id (HttpOnly).",
                                     responses={401: {"description": "Неверный email или пароль"}})
async def vibration_isolator_login(
    dto: VibrationIsolatorLoginDto,
    response: Response,
    auth: VibrationIsolatorAuthService = Depends(get_vibration_isolator_auth_service),
):
    session_id, user = await auth.login(dto.email, dto.password)
    vibration_isolator_set_session_cookie(response, session_id)  # → заголовок Set-Cookie
    return {"user": VibrationIsolatorUserResponseDto.model_validate(user)}


@vibration_isolator_auth_router.post("/logout", summary="Деавторизация (выход)",
                                     description="Удаляет сессию из Redis и стирает куку.")
async def vibration_isolator_logout(
    response: Response,
    session_id: str | None = Depends(vibration_isolator_cookie_scheme),
    auth: VibrationIsolatorAuthService = Depends(get_vibration_isolator_auth_service),
):
    if session_id:
        await auth.logout(session_id)
    response.delete_cookie(VIBRATION_ISOLATOR_SESSION_COOKIE, path="/")
    return {"ok": True, "message": "Вы вышли из аккаунта"}


@vibration_isolator_auth_router.get("/me", response_model=VibrationIsolatorUserResponseDto,
                                    summary="Текущий пользователь по сессии",
                                    responses={401: {"description": "Нет куки сессии или сессия истекла"}})
async def vibration_isolator_me(user: VibrationIsolatorCurrentUser):
    return user

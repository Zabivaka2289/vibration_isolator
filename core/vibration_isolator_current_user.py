"""
vibration_isolator: функция-singleton текущего пользователя (ЛР-3).

В ЛР-3 авторизации ещё нет, поэтому пользователь-«создатель» ЗАФИКСИРОВАН
константой. Все методы домена услуг получают его только через эту функцию
(Depends(get_vibration_isolator_current_user)), а не из запроса клиента.
ЛР-4: REST API (/api/...) больше НЕ использует эту функцию — пользователь
берётся из сессии (modules/vibration_isolator_auth/vibration_isolator_session_guard.py).
Функция осталась только для HTML-страниц ЛР-2 (api/vibration_isolator_handlers.py).

Singleton: объект VibrationIsolatorCurrentUser создаётся один раз на всё
приложение, при каждом следующем вызове возвращается тот же самый объект.
"""

VIBRATION_ISOLATOR_CURRENT_USER_ID = 1  # константа: id создателя (moderator@vibration.ru)


class VibrationIsolatorCurrentUser:
    _instance: "VibrationIsolatorCurrentUser | None" = None

    def __new__(cls):
        if cls._instance is None:                 # первый вызов — создаём объект
            cls._instance = super().__new__(cls)
            cls._instance.id = VIBRATION_ISOLATOR_CURRENT_USER_ID
        return cls._instance                      # дальше — всегда тот же объект


def get_vibration_isolator_current_user() -> VibrationIsolatorCurrentUser:
    """Текущий пользователь (создатель) для всех методов ЛР-3."""
    return VibrationIsolatorCurrentUser()

"""
vibration_isolator: DTO полей услуги, которые заполняет пользователь (кнопка «Далее»).

  title        — название, 3–100 символов     (обязательно)
  stiffness    — жёсткость > 0, Н/мм          (обязательно)
  freq         — собственная частота > 0, Гц  (обязательно)
  description  — описание до 500 символов     (необязательно)

Системных полей (id, status, creator_id) здесь НЕТ — их с клиента передавать
нельзя, они вычисляются на бэкенде. Лишние поля запрещены (extra="forbid").
"""
from pydantic import BaseModel, ConfigDict, field_validator


class VibrationIsolatorCreateDto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str
    stiffness: int
    freq: float
    description: str | None = None

    @field_validator("title")
    @classmethod
    def vibration_isolator_check_title(cls, v: str) -> str:
        if not 3 <= len(v) <= 100:
            raise ValueError("Название должно быть от 3 до 100 символов")
        return v

    @field_validator("stiffness")
    @classmethod
    def vibration_isolator_check_stiffness(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Жёсткость должна быть больше 0")
        return v

    @field_validator("freq")
    @classmethod
    def vibration_isolator_check_freq(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Собственная частота должна быть больше 0")
        return v

    @field_validator("description")
    @classmethod
    def vibration_isolator_check_description(cls, v: str | None) -> str | None:
        if v is not None and len(v) > 500:
            raise ValueError("Описание должно быть не длиннее 500 символов")
        return v or None

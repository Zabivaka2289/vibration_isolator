"""
vibration_isolator: DTO шага 2 «Опубликовать» — PUT /api/vibration_isolators/{id}/publish.

  description — краткое описание до 500 символов (необязательно)
  stiffness   — жёсткость > 0, Н/мм             (обязательно для публикации)
  freq        — собственная частота > 0, Гц     (обязательно для публикации)
Лишние поля (в т.ч. status, creator_id) запрещены.
"""
from pydantic import BaseModel, ConfigDict, field_validator


class VibrationIsolatorPublishDto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, json_schema_extra={
        "example": {"description": "Для насоса 100 кг, снижение вибрации до 85%", "stiffness": 60, "freq": 4.8}
    })

    description: str | None = None
    stiffness: int
    freq: float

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

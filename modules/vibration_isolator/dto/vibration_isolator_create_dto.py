"""
vibration_isolator: DTO шага 1 «Далее» — создание черновика.

  title — название, 3–100 символов (обязательно).
  Фото и видео передаются файлами в том же запросе (form-data), не через DTO.

Системных полей (id, status, creator_id, created_at, formed_at) здесь НЕТ —
с клиента их передавать нельзя, они вычисляются на бэкенде.
"""
from pydantic import BaseModel, ConfigDict, field_validator


class VibrationIsolatorCreateDto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str

    @field_validator("title")
    @classmethod
    def vibration_isolator_check_title(cls, v: str) -> str:
        if not 3 <= len(v) <= 100:
            raise ValueError("Название должно быть от 3 до 100 символов")
        return v

"""
vibration_isolator: DTO фильтров списка услуг (query-параметры, все необязательны).
  /api/vibration_isolators?search=пруж&min_stiffness=30&max_stiffness=80
Фильтрация по полю темы — жёсткости (Н/мм): от и до.
"""
from pydantic import BaseModel, ConfigDict, Field


class VibrationIsolatorFiltersDto(BaseModel):
    model_config = ConfigDict(extra="forbid")

    search: str | None = None                      # поиск по названию и описанию (ILIKE)
    min_stiffness: int | None = Field(None, ge=0)
    max_stiffness: int | None = Field(None, ge=0)

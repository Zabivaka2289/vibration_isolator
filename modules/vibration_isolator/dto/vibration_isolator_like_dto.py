"""
vibration_isolator: DTO лайка. Тело запроса: {"like": 1} — поставить, {"like": 0} — отменить.
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict


class VibrationIsolatorLikeDto(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {"like": 1}})

    like: Literal[0, 1]

"""
vibration_isolator: DTO ответов (сериализаторы) — модель БД → JSON.

  VibrationIsolatorListItemDto  — элемент списка: + is_mine  (0/1 — я создатель?)
  VibrationIsolatorFeedItemDto  — карточка ленты: + likes, is_liked (0/1 — я лайкнул?), is_mine (0/1 — моя?)
  VibrationIsolatorDraftDto     — черновик / результат «Далее» и публикации: + status, created_at, formed_at
  VibrationIsolatorLikeResultDto — результат лайка

image_url / video_url — полные адреса файлов в MinIO, собираются из имён файлов (поля image, video).
creator_id наружу не отдаётся — вместо него признак is_mine.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VibrationIsolatorBaseDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    stiffness: int | None = None   # у черновика до публикации пусто
    freq: float | None = None
    description: str | None = None
    image_url: str | None = None
    video_url: str | None = None


class VibrationIsolatorListItemDto(VibrationIsolatorBaseDto):
    is_mine: int  # 1 — создатель услуги = текущий пользователь, 0 — нет


class VibrationIsolatorAttributeDto(BaseModel):
    """Дополнительное поле услуги: наименование атрибута, значение, единица измерения."""
    name: str
    value: str
    unit: str | None = None


class VibrationIsolatorFeedItemDto(VibrationIsolatorBaseDto):
    likes: int     # всего лайков у услуги
    is_liked: int  # 1 — текущий пользователь лайкнул, 0 — нет
    is_mine: int   # 1 — карточку создал текущий пользователь, 0 — нет
    attributes: list[VibrationIsolatorAttributeDto] = []  # доп. поля (атрибуты и их значения)


class VibrationIsolatorDraftDto(VibrationIsolatorBaseDto):
    status: str                       # draft / published
    created_at: datetime              # дата создания (кнопка «Далее»)
    formed_at: datetime | None = None # дата формирования (кнопка «Опубликовать»)


class VibrationIsolatorLikeResultDto(BaseModel):
    vibration_isolator_id: int
    is_liked: int
    likes: int

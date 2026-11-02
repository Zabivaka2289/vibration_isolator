"""
vibration_isolator: DTO ответов (сериализаторы) — модель БД → JSON.

  VibrationIsolatorListItemDto  — элемент списка: + is_mine  (0/1 — я создатель?)
  VibrationIsolatorFeedItemDto  — карточка ленты: + likes, is_liked (0/1 — я лайкнул?)
  VibrationIsolatorDraftDto     — черновик / результат добавления и публикации: + status
  VibrationIsolatorLikeResultDto — результат лайка

image_url / video_url — полные адреса файлов в MinIO, собираются из имён файлов (поля image, video).
creator_id наружу не отдаётся — вместо него признак is_mine.
"""
from pydantic import BaseModel, ConfigDict


class VibrationIsolatorBaseDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    stiffness: int
    freq: float
    description: str | None = None
    image_url: str | None = None
    video_url: str | None = None


class VibrationIsolatorListItemDto(VibrationIsolatorBaseDto):
    is_mine: int  # 1 — создатель услуги = текущий пользователь, 0 — нет


class VibrationIsolatorFeedItemDto(VibrationIsolatorBaseDto):
    likes: int     # всего лайков у услуги
    is_liked: int  # 1 — текущий пользователь лайкнул, 0 — нет


class VibrationIsolatorDraftDto(VibrationIsolatorBaseDto):
    status: str    # draft / published


class VibrationIsolatorLikeResultDto(BaseModel):
    vibration_isolator_id: int
    is_liked: int
    likes: int

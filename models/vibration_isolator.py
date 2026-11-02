"""
vibration_isolator: модель услуги — виброизолятор (таблица vibration_isolators).

Поля, которые заполняет пользователь (страница «Добавить» → кнопка «Далее»):
  title        — название                       (обязательно)
  stiffness    — жёсткость, Н/мм                (обязательно)
  freq         — собственная частота, Гц        (обязательно)
  description  — описание                       (НЕобязательно, NULL)
  image        — имя файла фото в MinIO          (НЕобязательно, NULL)
  video        — имя файла видео в MinIO         (НЕобязательно, NULL)

Системные поля (с клиента менять нельзя, вычисляются на бэкенде):
  id           — первичный ключ
  status       — draft (черновик) → published (опубликован) → deleted (удалён)
  creator_id   — создатель услуги (FK → users.id)
created_at НЕ добавляется.
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey

from core.config import settings
from db.base import Base

# Статусы услуги
VIBRATION_ISOLATOR_STATUS_DRAFT = "draft"
VIBRATION_ISOLATOR_STATUS_PUBLISHED = "published"
VIBRATION_ISOLATOR_STATUS_DELETED = "deleted"


def vibration_isolator_file_url(file_name: str | None) -> str | None:
    """Имя файла в MinIO → полный адрес: http://localhost:9000/<бакет>/<файл>."""
    if not file_name:
        return None
    return f"{settings.MINIO_PUBLIC_URL}/{settings.MINIO_BUCKET}/{file_name}"


class VibrationIsolator(Base):
    __tablename__ = "vibration_isolators"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    stiffness = Column(Integer, nullable=False)
    freq = Column(Float, nullable=False)
    description = Column(String(500), nullable=True)
    image = Column(String(255), nullable=True)
    video = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False,
                    default=VIBRATION_ISOLATOR_STATUS_DRAFT, server_default=VIBRATION_ISOLATOR_STATUS_DRAFT)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Полные адреса файлов — вычисляются, в БД хранится только имя файла
    @property
    def image_url(self) -> str | None:
        return vibration_isolator_file_url(self.image)

    @property
    def video_url(self) -> str | None:
        return vibration_isolator_file_url(self.video)

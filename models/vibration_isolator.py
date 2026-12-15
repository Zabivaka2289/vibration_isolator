"""
vibration_isolator: модель услуги — виброизолятор (таблица vibration_isolators).

Страница «Добавить» в два шага:
  шаг 1, кнопка «Далее» (создаётся черновик):
    title        — название                       (NOT NULL — заполняется сразу)
    image        — имя файла фото в MinIO          (NOT NULL — заполняется сразу)
    video        — имя файла видео в MinIO         (NOT NULL — заполняется сразу)
  шаг 2, кнопка «Опубликовать» (у черновика эти поля ещё пустые → NULL):
    description  — краткое описание               (NULL)
    stiffness    — жёсткость, Н/мм                (NULL до публикации)
    freq         — собственная частота, Гц        (NULL до публикации)

Системные поля (с клиента менять нельзя, вычисляются на бэкенде):
  id           — первичный ключ
  status       — draft (черновик) → published (опубликован) → deleted (удалён)
  creator_id   — создатель услуги (FK → users.id)
  created_at   — дата создания (по кнопке «Далее»)
  formed_at    — дата формирования (по кнопке «Опубликовать»), до публикации NULL
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func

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
    stiffness = Column(Integer, nullable=True)
    freq = Column(Float, nullable=True)
    description = Column(String(500), nullable=True)
    image = Column(String(255), nullable=False)
    video = Column(String(255), nullable=False)
    status = Column(String(20), nullable=False,
                    default=VIBRATION_ISOLATOR_STATUS_DRAFT, server_default=VIBRATION_ISOLATOR_STATUS_DRAFT)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    formed_at = Column(DateTime, nullable=True)

    # Полные адреса файлов — вычисляются, в БД хранится только имя файла
    @property
    def image_url(self) -> str | None:
        return vibration_isolator_file_url(self.image)

    @property
    def video_url(self) -> str | None:
        return vibration_isolator_file_url(self.video)

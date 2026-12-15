"""
vibration_isolator: «модуль» домена услуг — связывает репозиторий, MinIO и сервис через Depends.
  get_db() → VibrationIsolatorRepository → VibrationIsolatorService ← VibrationIsolatorMinioService
"""
from functools import lru_cache

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from modules.vibration_isolator.repositories.vibration_isolator_repository import VibrationIsolatorRepository
from modules.vibration_isolator.services.vibration_isolator_minio_service import VibrationIsolatorMinioService
from modules.vibration_isolator.services.vibration_isolator_service import VibrationIsolatorService


def get_vibration_isolator_repository(db: AsyncSession = Depends(get_db)) -> VibrationIsolatorRepository:
    return VibrationIsolatorRepository(db)


@lru_cache
def get_vibration_isolator_minio_service() -> VibrationIsolatorMinioService:
    return VibrationIsolatorMinioService()   # один клиент MinIO на всё приложение


def get_vibration_isolator_service(
    repository: VibrationIsolatorRepository = Depends(get_vibration_isolator_repository),
    minio: VibrationIsolatorMinioService = Depends(get_vibration_isolator_minio_service),
) -> VibrationIsolatorService:
    return VibrationIsolatorService(repository, minio)

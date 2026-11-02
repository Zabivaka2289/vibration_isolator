"""
vibration_isolator: сервис MinIO (Silo) — хранение фото и видео услуг.

  1) файл из запроса → MinIO (бакет media) под сгенерированным латинским именем,
     например vibration_isolator_image_3f9a1c2b.png;
  2) в БД (поля image / video) сохраняется только ИМЯ файла;
  3) полный адрес http://localhost:9000/media/<имя> собирается при выдаче (VibrationIsolator.image_url).

Клиент MinIO синхронный — вызовы оборачиваются в run_in_threadpool.
"""
import io
import json
import uuid

from minio import Minio
from starlette.concurrency import run_in_threadpool

from core.config import settings

VIBRATION_ISOLATOR_IMAGE_TYPES = {"image/jpeg": "jpg", "image/jpg": "jpg", "image/png": "png",
                                  "image/gif": "gif", "image/webp": "webp"}
VIBRATION_ISOLATOR_VIDEO_TYPES = {"video/mp4": "mp4", "video/webm": "webm", "video/quicktime": "mov"}


class VibrationIsolatorMinioService:
    def __init__(self):
        self.bucket = settings.MINIO_BUCKET
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_USE_SSL,
        )
        self._bucket_ready = False

    def _ensure_bucket(self) -> None:
        """Если бакета нет — создаём и открываем на чтение (чтобы фото/видео открывались по ссылке)."""
        if self._bucket_ready:
            return
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)
            policy = {"Version": "2012-10-17", "Statement": [{
                "Effect": "Allow", "Principal": {"AWS": ["*"]},
                "Action": ["s3:GetObject"], "Resource": [f"arn:aws:s3:::{self.bucket}/*"]}]}
            self.client.set_bucket_policy(self.bucket, json.dumps(policy))
        self._bucket_ready = True

    async def upload(self, data: bytes, content_type: str, kind: str, ext: str) -> str:
        """Загружает файл и возвращает его ИМЯ (оно сохраняется в БД). kind: image / video."""
        file_name = f"vibration_isolator_{kind}_{uuid.uuid4().hex[:8]}.{ext}"

        def _put():
            self._ensure_bucket()
            self.client.put_object(self.bucket, file_name, io.BytesIO(data), length=len(data),
                                   content_type=content_type)

        await run_in_threadpool(_put)
        return file_name

    async def delete(self, file_name: str | None) -> None:
        """Удаляет старый файл при замене. Исходные фото vibro1..5 не трогаем."""
        if not file_name or not file_name.startswith("vibration_isolator_"):
            return
        try:
            await run_in_threadpool(self.client.remove_object, self.bucket, file_name)
        except Exception as error:
            print("vibration_isolator: не удалось удалить файл из MinIO:", error)

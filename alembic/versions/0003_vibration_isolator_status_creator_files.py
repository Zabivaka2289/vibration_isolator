"""vibration_isolator: ЛР-3 — статусы, создатель, имена файлов; убрано поле type

Таблица vibration_isolators:
  + status      VARCHAR(20) NOT NULL  (draft / published / deleted) — вместо is_deleted
  + creator_id  INTEGER NOT NULL FK → users.id
  + image, video VARCHAR(255) NULL    — имена файлов в MinIO (вместо полных ссылок image_url, video_url)
  - type, is_deleted, image_url, video_url
Существующие записи: удалённые → deleted, остальные → published,
создатель — первый пользователь (модератор), имена файлов берутся из старых ссылок.

Revision ID: 0003
Revises: 0002
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ---- статус вместо is_deleted ----
    op.add_column("vibration_isolators",
                  sa.Column("status", sa.String(length=20), nullable=False, server_default="published"))
    op.execute("UPDATE vibration_isolators SET status = 'deleted' WHERE is_deleted = true")
    op.alter_column("vibration_isolators", "status", server_default="draft")

    # ---- создатель ----
    op.add_column("vibration_isolators", sa.Column("creator_id", sa.Integer(), nullable=True))
    op.execute("UPDATE vibration_isolators SET creator_id = (SELECT MIN(id) FROM users)")
    op.create_foreign_key("fk_vibration_isolators_creator_id_users", "vibration_isolators", "users",
                          ["creator_id"], ["id"])
    op.alter_column("vibration_isolators", "creator_id", nullable=False)

    # ---- имена файлов вместо ссылок ----
    op.add_column("vibration_isolators", sa.Column("image", sa.String(length=255), nullable=True))
    op.add_column("vibration_isolators", sa.Column("video", sa.String(length=255), nullable=True))
    # из ссылки http://localhost:9000/media/vibro1.png берём имя файла vibro1.png
    op.execute("""
        UPDATE vibration_isolators SET
          image = CASE
                    WHEN image_url LIKE '%/media/%' THEN regexp_replace(image_url, '^.*/', '')
                    WHEN id BETWEEN 1 AND 5 THEN 'vibro' || id || '.png'
                  END,
          video = CASE
                    WHEN video_url LIKE '%/media/%' THEN regexp_replace(video_url, '^.*/', '')
                    WHEN id BETWEEN 1 AND 5 THEN 'vibro' || id || '.mp4'
                  END
    """)

    op.drop_column("vibration_isolators", "image_url")
    op.drop_column("vibration_isolators", "video_url")
    op.drop_column("vibration_isolators", "is_deleted")
    op.drop_column("vibration_isolators", "type")


def downgrade() -> None:
    op.add_column("vibration_isolators", sa.Column("type", sa.String(length=50), nullable=False,
                                                   server_default="Пружинный"))
    op.add_column("vibration_isolators", sa.Column("is_deleted", sa.Boolean(), nullable=False,
                                                   server_default=sa.text("false")))
    op.add_column("vibration_isolators", sa.Column("image_url", sa.String(length=255), nullable=True))
    op.add_column("vibration_isolators", sa.Column("video_url", sa.String(length=255), nullable=True))
    op.execute("UPDATE vibration_isolators SET is_deleted = (status = 'deleted'), "
               "image_url = 'http://localhost:9000/media/' || image, "
               "video_url = 'http://localhost:9000/media/' || video")
    op.drop_column("vibration_isolators", "video")
    op.drop_column("vibration_isolators", "image")
    op.drop_constraint("fk_vibration_isolators_creator_id_users", "vibration_isolators", type_="foreignkey")
    op.drop_column("vibration_isolators", "creator_id")
    op.drop_column("vibration_isolators", "status")

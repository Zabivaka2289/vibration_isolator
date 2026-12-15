"""vibration_isolator: фото и видео обязательны (заполняются по кнопке «Далее»)

По кнопке «Далее» заполняются 3 поля: title, image, video — они NOT NULL.
Необязательные (NULL) — то, что заполняется по «Опубликовать»: description, stiffness, freq, formed_at.

Revision ID: 0006
Revises: 0005
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # старые записи без файлов получают стандартные файлы из MinIO
    op.execute("UPDATE vibration_isolators SET image = 'vibro1.png' WHERE image IS NULL")
    op.execute("UPDATE vibration_isolators SET video = 'vibro1.mp4' WHERE video IS NULL")
    op.alter_column("vibration_isolators", "image", existing_type=sa.String(255), nullable=False)
    op.alter_column("vibration_isolators", "video", existing_type=sa.String(255), nullable=False)


def downgrade() -> None:
    op.alter_column("vibration_isolators", "image", existing_type=sa.String(255), nullable=True)
    op.alter_column("vibration_isolators", "video", existing_type=sa.String(255), nullable=True)

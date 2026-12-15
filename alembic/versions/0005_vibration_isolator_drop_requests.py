"""vibration_isolator: удаление таблицы заявок vibration_isolator_requests (ЛР-4 по заданию)

По заданию ЛР-4 нужны только услуги (виброизоляторы), лайки и пользователи —
таблица заявок не используется и удаляется.

Revision ID: 0005
Revises: 0004
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP TABLE IF EXISTS vibration_isolator_requests")


def downgrade() -> None:
    op.create_table(
        "vibration_isolator_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"),
        sa.Column("author_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("vibration_isolator_id", sa.Integer(),
                  sa.ForeignKey("vibration_isolators.id"), nullable=True),
    )

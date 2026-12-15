"""vibration_isolator: двухшаговое добавление — поля по теме необязательны, даты создания и формирования

  stiffness, freq  → NULL допускается (у черновика после «Далее» они ещё не заполнены)
  + created_at     TIMESTAMP NOT NULL DEFAULT now()  — дата создания (кнопка «Далее»)
  + formed_at      TIMESTAMP NULL                    — дата формирования (кнопка «Опубликовать»)
У уже опубликованных/удалённых записей formed_at = created_at.

Revision ID: 0004
Revises: 0003
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("vibration_isolators", "stiffness", existing_type=sa.Integer(), nullable=True)
    op.alter_column("vibration_isolators", "freq", existing_type=sa.Float(), nullable=True)
    op.add_column("vibration_isolators", sa.Column("created_at", sa.DateTime(), nullable=False,
                                                   server_default=sa.func.now()))
    op.add_column("vibration_isolators", sa.Column("formed_at", sa.DateTime(), nullable=True))
    op.execute("UPDATE vibration_isolators SET formed_at = created_at WHERE status <> 'draft'")


def downgrade() -> None:
    op.drop_column("vibration_isolators", "formed_at")
    op.drop_column("vibration_isolators", "created_at")
    op.execute("UPDATE vibration_isolators SET stiffness = COALESCE(stiffness, 1), freq = COALESCE(freq, 1)")
    op.alter_column("vibration_isolators", "freq", existing_type=sa.Float(), nullable=False)
    op.alter_column("vibration_isolators", "stiffness", existing_type=sa.Integer(), nullable=False)

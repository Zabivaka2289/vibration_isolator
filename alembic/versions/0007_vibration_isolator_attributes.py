"""vibration_isolator: атрибуты услуги — таблица атрибутов и вертикальная таблица значений

  + vibration_isolator_attributes        (id, name, unit)                    — справочник атрибутов
  + vibration_isolator_attribute_values  (id, vibration_isolator_id, attribute_id, value)
                                          — значения атрибутов: многие-ко-многим «атрибуты ↔ услуги»
Заполняются 5 атрибутов и их значения для 5 исходных виброизоляторов.

Revision ID: 0007
Revises: 0006
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ATTRIBUTES = [
    (1, "Максимальная нагрузка", "кг"),
    (2, "Материал", None),
    (3, "Габариты (Д×Ш×В)", "мм"),
    (4, "Рабочая температура", "°C"),
    (5, "Эффективность виброизоляции", "%"),
]
# vibration_isolator_id -> {attribute_id: value}
VALUES = {
    1: {1: "120", 2: "Сталь 65Г, резиновые прокладки", 3: "120×120×95", 4: "−40…+80", 5: "85"},
    2: {1: "80", 2: "Резина НО-68, сталь Ст3", 3: "60×60×45", 4: "−30…+70", 5: "75"},
    3: {1: "200", 2: "Сталь 60С2А", 3: "160×160×130", 4: "−40…+90", 5: "90"},
    4: {1: "150", 2: "Резина НО-68, сталь Ст3", 3: "80×80×55", 4: "−30…+70", 5: "80"},
    5: {1: "90", 2: "Сталь 65Г", 3: "90×90×70", 4: "−40…+80", 5: "82"},
}


def upgrade() -> None:
    attrs = op.create_table(
        "vibration_isolator_attributes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False, unique=True),
        sa.Column("unit", sa.String(length=20), nullable=True),
    )
    op.create_index("ix_vibration_isolator_attributes_id", "vibration_isolator_attributes", ["id"])
    values = op.create_table(
        "vibration_isolator_attribute_values",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("vibration_isolator_id", sa.Integer(), sa.ForeignKey("vibration_isolators.id"), nullable=False),
        sa.Column("attribute_id", sa.Integer(), sa.ForeignKey("vibration_isolator_attributes.id"), nullable=False),
        sa.Column("value", sa.String(length=255), nullable=False),
        sa.UniqueConstraint("vibration_isolator_id", "attribute_id", name="uq_vibration_isolator_attribute_value"),
    )
    op.create_index("ix_vibration_isolator_attribute_values_id", "vibration_isolator_attribute_values", ["id"])

    op.bulk_insert(attrs, [{"id": i, "name": n, "unit": u} for i, n, u in ATTRIBUTES])
    op.execute("SELECT setval('vibration_isolator_attributes_id_seq', (SELECT MAX(id) FROM vibration_isolator_attributes))")
    # значения — только для тех исходных виброизоляторов, которые есть в базе
    conn = op.get_bind()
    existing = {r[0] for r in conn.execute(sa.text("SELECT id FROM vibration_isolators WHERE id <= 5"))}
    op.bulk_insert(values, [
        {"vibration_isolator_id": vi, "attribute_id": a, "value": v}
        for vi, d in VALUES.items() if vi in existing for a, v in d.items()
    ])


def downgrade() -> None:
    op.drop_index("ix_vibration_isolator_attribute_values_id", table_name="vibration_isolator_attribute_values")
    op.drop_table("vibration_isolator_attribute_values")
    op.drop_index("ix_vibration_isolator_attributes_id", table_name="vibration_isolator_attributes")
    op.drop_table("vibration_isolator_attributes")

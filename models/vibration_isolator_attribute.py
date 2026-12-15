"""
vibration_isolator: дополнительные поля услуги (атрибуты) — «вертикальная» таблица.

  vibration_isolator_attributes        — справочник атрибутов (наименование + единица измерения)
  vibration_isolator_attribute_values  — значения атрибутов для конкретной услуги:
                                         связь «многие-ко-многим» между атрибутами и услугами
                                         (одна строка = значение одного атрибута у одного виброизолятора)

Так можно добавлять новые характеристики (нагрузка, материал, габариты …),
не меняя структуру таблицы vibration_isolators.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint

from db.base import Base


class VibrationIsolatorAttribute(Base):
    __tablename__ = "vibration_isolator_attributes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)   # наименование атрибута
    unit = Column(String(20), nullable=True)                  # единица измерения (может не быть)


class VibrationIsolatorAttributeValue(Base):
    __tablename__ = "vibration_isolator_attribute_values"
    __table_args__ = (UniqueConstraint("vibration_isolator_id", "attribute_id",
                                       name="uq_vibration_isolator_attribute_value"),)

    id = Column(Integer, primary_key=True, index=True)
    vibration_isolator_id = Column(Integer, ForeignKey("vibration_isolators.id"), nullable=False)
    attribute_id = Column(Integer, ForeignKey("vibration_isolator_attributes.id"), nullable=False)
    value = Column(String(255), nullable=False)               # значение атрибута

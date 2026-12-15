"""
vibration_isolator: репозиторий — работа с таблицами vibration_isolators и likes через ORM (SQLAlchemy).
Только запросы к БД, без бизнес-правил (они в сервисе).
"""
from sqlalchemy import select, or_, func, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.like import Like
from models.vibration_isolator_attribute import VibrationIsolatorAttribute, VibrationIsolatorAttributeValue
from models.vibration_isolator import (
    VibrationIsolator,
    VIBRATION_ISOLATOR_STATUS_DRAFT,
    VIBRATION_ISOLATOR_STATUS_PUBLISHED,
)
from modules.vibration_isolator.dto.vibration_isolator_filters_dto import VibrationIsolatorFiltersDto


class VibrationIsolatorRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------------- vibration_isolator: услуги ----------------
    def _published(self):
        return select(VibrationIsolator).where(VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_PUBLISHED)

    async def find_published(self, filters: VibrationIsolatorFiltersDto) -> list[VibrationIsolator]:
        """Список опубликованных с фильтрами."""
        query = self._published()
        if filters.search:
            pattern = f"%{filters.search}%"
            query = query.where(or_(VibrationIsolator.title.ilike(pattern),
                                    VibrationIsolator.description.ilike(pattern)))
        if filters.min_stiffness is not None:
            query = query.where(VibrationIsolator.stiffness >= filters.min_stiffness)
        if filters.max_stiffness is not None:
            query = query.where(VibrationIsolator.stiffness <= filters.max_stiffness)
        result = await self.db.execute(query.order_by(VibrationIsolator.id))
        return list(result.scalars().all())

    async def find_published_first(self) -> VibrationIsolator | None:
        result = await self.db.execute(self._published().order_by(VibrationIsolator.id).limit(1))
        return result.scalar_one_or_none()

    async def find_published_after(self, vibration_isolator_id: int) -> VibrationIsolator | None:
        """Следующая опубликованная услуга после указанного id."""
        result = await self.db.execute(
            self._published().where(VibrationIsolator.id > vibration_isolator_id)
            .order_by(VibrationIsolator.id).limit(1)
        )
        return result.scalar_one_or_none()

    async def find_published_by_id(self, vibration_isolator_id: int) -> VibrationIsolator | None:
        result = await self.db.execute(self._published().where(VibrationIsolator.id == vibration_isolator_id))
        return result.scalar_one_or_none()

    async def find_by_id(self, vibration_isolator_id: int) -> VibrationIsolator | None:
        return await self.db.get(VibrationIsolator, vibration_isolator_id)

    async def find_draft(self, creator_id: int) -> VibrationIsolator | None:
        """Черновик пользователя (не более одного)."""
        result = await self.db.execute(
            select(VibrationIsolator)
            .where(VibrationIsolator.creator_id == creator_id,
                   VibrationIsolator.status == VIBRATION_ISOLATOR_STATUS_DRAFT)
            .order_by(VibrationIsolator.id).limit(1)
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict) -> VibrationIsolator:
        item = VibrationIsolator(**data)
        self.db.add(item)
        await self.db.commit()
        await self.db.refresh(item)
        return item

    async def update(self, vibration_isolator_id: int, data: dict) -> VibrationIsolator:
        await self.db.execute(
            update(VibrationIsolator).where(VibrationIsolator.id == vibration_isolator_id).values(**data)
        )
        await self.db.commit()
        item = await self.find_by_id(vibration_isolator_id)
        await self.db.refresh(item)
        return item

    # ---------------- vibration_isolator: атрибуты (доп. поля услуги) ----------------
    async def find_attributes(self, vibration_isolator_id: int) -> list[dict]:
        """Наименования атрибутов и их значения для услуги (вертикальная таблица значений)."""
        result = await self.db.execute(
            select(VibrationIsolatorAttribute.name, VibrationIsolatorAttribute.unit,
                   VibrationIsolatorAttributeValue.value)
            .join(VibrationIsolatorAttributeValue,
                  VibrationIsolatorAttributeValue.attribute_id == VibrationIsolatorAttribute.id)
            .where(VibrationIsolatorAttributeValue.vibration_isolator_id == vibration_isolator_id)
            .order_by(VibrationIsolatorAttribute.id)
        )
        return [{"name": n, "unit": u, "value": v} for n, u, v in result.all()]

    # ---------------- vibration_isolator: лайки ----------------
    async def is_liked(self, user_id: int, vibration_isolator_id: int) -> bool:
        result = await self.db.execute(select(Like.id).where(
            Like.user_id == user_id, Like.vibration_isolator_id == vibration_isolator_id))
        return result.first() is not None

    async def count_likes(self, vibration_isolator_id: int) -> int:
        result = await self.db.execute(
            select(func.count(Like.id)).where(Like.vibration_isolator_id == vibration_isolator_id))
        return result.scalar_one()

    async def add_like(self, user_id: int, vibration_isolator_id: int) -> None:
        self.db.add(Like(user_id=user_id, vibration_isolator_id=vibration_isolator_id))
        await self.db.commit()

    async def remove_like(self, user_id: int, vibration_isolator_id: int) -> None:
        await self.db.execute(delete(Like).where(
            Like.user_id == user_id, Like.vibration_isolator_id == vibration_isolator_id))
        await self.db.commit()

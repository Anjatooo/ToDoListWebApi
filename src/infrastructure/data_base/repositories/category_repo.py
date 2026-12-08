from uuid import UUID
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.entities.category import Category
from src.infrastructure.data_base.models import CategoryBase


class SqlAlchemyCategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _to_entity(self, orm_category: CategoryBase) -> Category:
        return Category(
            _id=orm_category.id,
            uuid_user=orm_category.id_user,
            name=orm_category.name
        )

    async def add(self, category: Category) -> None:
        orm_category = CategoryBase(
            id=category.id,
            id_user=category.uuid_user,
            name=category.name
        )
        self._session.add(orm_category)

    async def get_by_id(self, category_id: UUID) -> Category | None:
        orm_category = await self._session.get(CategoryBase, category_id)
        return self._to_entity(orm_category) if orm_category else None

    async def get_all_by_user_id(self, uuid_user: UUID) -> list[Category]:
        stmt = select(CategoryBase).where(CategoryBase.id_user == uuid_user)
        result = await self._session.scalars(stmt)
        return [self._to_entity(row) for row in result.all()]

    async def get_by_name(self, uuid_user: UUID, category_name: str) -> Category | None:
        stmt = select(CategoryBase).where(
            CategoryBase.id_user == uuid_user,
            CategoryBase.name == category_name,
        )
        orm_category = await self._session.scalar(stmt)
        return self._to_entity(orm_category) if orm_category else None

    async def update(self, update_info: Category) -> Category | None:
        orm_category = await self._session.get(CategoryBase, update_info._id)
        if not orm_category:
            return None

        orm_category.name = update_info.name

        return self._to_entity(orm_category)

    async def delete(self, category_id: UUID) -> bool:
        stmt = delete(CategoryBase).where(CategoryBase.id == category_id)
        result = await self._session.execute(stmt)
        return result.rowcount > 0

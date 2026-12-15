# src/infrastructure/data_base/uow.py
from typing import Self
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.infrastructure.data_base.repositories import SqlAlchemyCategoryRepository
from src.infrastructure.data_base.repositories import SqlAlchemyTaskRepository
from src.infrastructure.data_base.repositories import SqlAlchemyUserRepository


class SqlAlchemyUnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        self.users = SqlAlchemyUserRepository(self._session)
        self.tasks = SqlAlchemyTaskRepository(self._session)
        self.categories = SqlAlchemyCategoryRepository(self._session)
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, *args: object
    ) -> None:
        if exc_type is not None:
            await self.rollback()
        await self._session.close()

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

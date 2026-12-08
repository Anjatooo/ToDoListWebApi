from typing import AsyncGenerator
from src.infrastructure.data_base.data_base import session_factory
from src.infrastructure.data_base.unit_of_work import SqlAlchemyUnitOfWork
from src.application.interfaces.unit_of_work import AbstractUnitOfWork

async def get_uow() -> AsyncGenerator[AbstractUnitOfWork, None]:
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        yield uow
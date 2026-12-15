from typing import Protocol, Self
from src.application.interfaces.repository import (
    AbstractionUserRepository,
    AbstractionTaskRepository,
    AbstractionCategoryRepository,
)


class AbstractUnitOfWork(Protocol):
    users: AbstractionUserRepository
    tasks: AbstractionTaskRepository
    categories: AbstractionCategoryRepository

    async def __aenter__(self) -> Self: ...
    async def __aexit__(self, *args) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...

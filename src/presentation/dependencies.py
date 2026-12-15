from typing import AsyncGenerator
from src.infrastructure.data_base.data_base import session_factory
from src.infrastructure.data_base.unit_of_work import SqlAlchemyUnitOfWork
from src.application.interfaces.unit_of_work import AbstractUnitOfWork
import os
from src.infrastructure.cache.redis_cache import RedisCache


def get_cache() -> RedisCache:
    redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
    return RedisCache(redis_url)

async def get_uow() -> AsyncGenerator[AbstractUnitOfWork, None]:
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        yield uow

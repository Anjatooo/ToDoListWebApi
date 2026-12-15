import json
from typing import Optional
from redis.asyncio import Redis
from uuid import UUID


class RedisCache:
    def __init__(self, redis_url: str):
        self._redis = Redis.from_url(redis_url, decode_responses=True)

    async def get_tasks(self, user_id: UUID) -> Optional[list]:
        """Получить кэш задач пользователя (список словарей)"""
        key = f"tasks:{user_id}"
        data = await self._redis.get(key)
        if data is None:
            return None
        return json.loads(data)

    async def set_tasks(self, user_id: UUID, tasks: list, ttl: int = 60):
        """Сохранить задачи в кэш на 60 секунд (tasks должен быть списком словарей)"""
        key = f"tasks:{user_id}"
        await self._redis.set(key, json.dumps(tasks, default=str), ex=ttl)

    async def invalidate_tasks(self, user_id: UUID):
        """Инвалидировать кэш задач пользователя"""
        key = f"tasks:{user_id}"
        await self._redis.delete(key)

    async def close(self):
        await self._redis.close()
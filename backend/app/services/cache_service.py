import json
from typing import Any

import redis

from app.core.config import settings


class CacheService:
    """Redis-based cache for frequently accessed data.

    Reduces repeated LLM calls and database queries by
    caching responses with a TTL.
    """

    def __init__(self, ttl: int = 300) -> None:
        self._redis: redis.Redis | None = None
        self.ttl = ttl

    @property
    def client(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(
                settings.redis_url,
                decode_responses=True,
            )
        return self._redis

    def get(self, key: str) -> Any | None:
        data = self.client.get(key)
        if data is None:
            return None
        return json.loads(data)

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        data = json.dumps(value)
        self.client.setex(key, ttl or self.ttl, data)

    def delete(self, key: str) -> None:
        self.client.delete(key)

    def exists(self, key: str) -> bool:
        return bool(self.client.exists(key))

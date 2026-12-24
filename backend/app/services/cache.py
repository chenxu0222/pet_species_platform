"""Redis 缓存封装。"""
import json
from typing import Any

from app.db import redis_client


def get_json(key: str) -> Any | None:
    v = redis_client.get(key)
    return json.loads(v) if v else None


def set_json(key: str, value: Any, ttl: int | None = None) -> None:
    redis_client.set(key, json.dumps(value, ensure_ascii=False), ex=ttl)


def delete(key: str) -> None:
    redis_client.delete(key)


def md5_key(prefix: str, digest: str) -> str:
    return f"{prefix}:{digest}"

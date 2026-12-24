"""通用依赖：从 Bearer token 解析当前用户。"""
from fastapi import Header, HTTPException

from app.db import redis_client


def get_current_user(authorization: str | None = Header(default=None)) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录")
    token = authorization[7:]
    uid = redis_client.get(f"token:{token}")
    if not uid:
        raise HTTPException(status_code=401, detail="登录已过期")
    return int(uid)

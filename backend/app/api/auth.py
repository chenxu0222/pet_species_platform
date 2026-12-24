"""微信登录。"""
import uuid

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db, redis_client
from app.models import User
from app.schemas import LoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    # 开发模式：未配置微信 appid/secret 时，用 code 作为 openid 占位
    if settings.wx_appid and settings.wx_secret:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                "https://api.weixin.qq.com/sns/jscode2session",
                params={
                    "appid": settings.wx_appid,
                    "secret": settings.wx_secret,
                    "js_code": req.code,
                    "grant_type": "authorization_code",
                },
            )
            data = r.json()
        openid = data.get("openid")
        if not openid:
            raise HTTPException(status_code=400, detail=f"微信登录失败: {data.get('errmsg')}")
    else:
        openid = req.code or "dev_openid"

    user = db.query(User).filter(User.openid == openid).first()
    if not user:
        user = User(openid=openid, nickname=req.nickname, avatar_url=req.avatar_url)
        db.add(user)
        db.commit()
        db.refresh(user)
    elif req.nickname:
        user.nickname = req.nickname
        db.commit()

    token = uuid.uuid4().hex
    redis_client.set(f"token:{token}", user.id, ex=7 * 24 * 3600)
    return {"token": token, "user_id": user.id, "nickname": user.nickname}

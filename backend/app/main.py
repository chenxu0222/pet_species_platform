"""FastAPI 主入口。"""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import auth, favorite, recognize, species, store
from app.config import settings

app = FastAPI(title="猫狗识别 + 宠物店展示平台", version="1.0.0")

# 小程序/Web 联调放开跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth.router, recognize.router, species.router, store.router, favorite.router):
    app.include_router(r, prefix="/api/v1")

# 上传图片静态访问
os.makedirs(settings.upload_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.upload_dir), name="static")

# 网页端静态访问（http://127.0.0.1:8000/web/）
web_dir = Path(__file__).resolve().parent.parent.parent / "web"
if web_dir.exists():
    app.mount("/web", StaticFiles(directory=str(web_dir), html=True), name="web")


@app.get("/health")
def health():
    return {"status": "ok"}

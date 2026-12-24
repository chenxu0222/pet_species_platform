"""数据库与 Redis 连接。"""
import redis
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# MySQL
engine = create_engine(
    settings.mysql_dsn, pool_pre_ping=True, pool_recycle=3600, echo=False
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Redis（Redis Stack，含 RedisSearch；统一 decode_responses=True）
redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)

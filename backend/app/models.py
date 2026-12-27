"""SQLAlchemy ORM 模型（与 init_db.sql 对齐）。"""
from datetime import datetime

from sqlalchemy import (
    JSON, DECIMAL, DateTime, Integer, String, Text, BigInteger, SmallInteger, func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    nickname: Mapped[str] = mapped_column(String(60), default="")
    avatar_url: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Species(Base):
    __tablename__ = "species"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    species_name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # 1猫 2狗
    alias: Mapped[str] = mapped_column(String(255), default="")
    appearance_desc: Mapped[str] = mapped_column(Text, nullable=False)
    characteristics: Mapped[str] = mapped_column(Text, nullable=False)
    habits: Mapped[str] = mapped_column(Text, nullable=False)
    suitable_owner: Mapped[str] = mapped_column(Text, nullable=False)
    care_tips: Mapped[str] = mapped_column(Text, default="")
    image_url: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )


class SpeciesImage(Base):
    __tablename__ = "species_images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    species_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    image_desc: Mapped[str] = mapped_column(String(255), default="")
    is_cover: Mapped[int] = mapped_column(SmallInteger, default=0)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class PetStore(Base):
    __tablename__ = "pet_store"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    longitude: Mapped[float] = mapped_column(DECIMAL(10, 7), nullable=False)
    latitude: Mapped[float] = mapped_column(DECIMAL(10, 7), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), default="")
    rating: Mapped[float] = mapped_column(DECIMAL(2, 1), default=5.0)
    business_hours: Mapped[str] = mapped_column(String(120), default="")
    cover_url: Mapped[str] = mapped_column(String(500), default="")
    intro: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class StorePet(Base):
    __tablename__ = "store_pets"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    store_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    species_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    pet_name: Mapped[str] = mapped_column(String(60), default="")
    age: Mapped[str] = mapped_column(String(30), default="")
    gender: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)  # 1公2母
    price: Mapped[float] = mapped_column(DECIMAL(10, 2), default=0)
    image_urls: Mapped[list | None] = mapped_column(JSON, nullable=True)
    owner_comment: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RagChunk(Base):
    __tablename__ = "rag_chunks"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    species_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    chunk_type: Mapped[str] = mapped_column(String(30), nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    chroma_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=True)
    chunk_index: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Favorite(Base):
    __tablename__ = "favorite"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    target_type: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # 1物种 2宠物
    target_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RecognitionLog(Base):
    __tablename__ = "recognition_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    image_md5: Mapped[str] = mapped_column(String(32), nullable=False)
    recognized_species: Mapped[str] = mapped_column(String(100), nullable=True)
    confidence: Mapped[float | None] = mapped_column(DECIMAL(5, 4), nullable=True)
    rag_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)
    cost_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

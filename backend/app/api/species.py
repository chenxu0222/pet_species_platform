"""功能2：物种名称查询 + 外貌描述查询。"""
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import Species, SpeciesImage
from app.schemas import DescribeRequest
from app.services import cache
from app.services.embedding import embed_async
from app.services.chains import describe_chain
from app.services.rag import search

router = APIRouter(prefix="/species", tags=["species"])


def _detail(sp: Species, images: list[SpeciesImage]) -> dict:
    return {
        "id": sp.id,
        "species_name": sp.species_name,
        "category": sp.category,
        "alias": sp.alias,
        "appearance_desc": sp.appearance_desc,
        "characteristics": sp.characteristics,
        "habits": sp.habits,
        "suitable_owner": sp.suitable_owner,
        "care_tips": sp.care_tips,
        "image_url": sp.image_url,
        "images": [
            {"image_url": i.image_url, "image_desc": i.image_desc} for i in images
        ],
    }


@router.post("/describe")
async def describe(req: DescribeRequest, db: Session = Depends(get_db)):
    """外貌描述 → 候选物种 + 图片。"""
    # 1) 用 LangChain 链提炼检索关键词 + 判断猫狗（强制 JSON）
    raw = await describe_chain.ainvoke({"description": req.description})
    try:
        info = json.loads(raw)
    except json.JSONDecodeError:
        info = {"keywords": req.description, "category": "不确定"}
    keywords = info.get("keywords") or req.description

    # 2) RAG 检索
    vec = await embed_async(keywords, text_type="query")
    hits = search(vec, top_k=settings.describe_top_k)

    # 3) 聚合候选 + 封面图
    seen: set[int] = set()
    candidates = []
    for h in hits:
        sid = h["species_id"]
        if sid in seen:
            continue
        seen.add(sid)
        sp = db.query(Species).filter(Species.id == sid).first()
        if not sp:
            continue
        cover = (
            db.query(SpeciesImage)
            .filter(SpeciesImage.species_id == sid, SpeciesImage.is_cover == 1)
            .first()
        )
        candidates.append({
            "id": sp.id,
            "species_name": sp.species_name,
            "category": sp.category,
            "image_url": cover.image_url if cover else sp.image_url,
            "appearance_desc": sp.appearance_desc[:120],
            "score": round(h["score"], 4),
        })

    return {"keywords": keywords, "category": info.get("category"), "candidates": candidates}


@router.get("/{name}")
async def get_by_name(name: str, db: Session = Depends(get_db)):
    """物种名称查询。"""
    key = f"species:name:{name}"
    cached = cache.get_json(key)
    if cached:
        return cached

    sp = (
        db.query(Species)
        .filter(Species.species_name == name, Species.status == 1)
        .first()
    )
    if not sp:
        sp = (
            db.query(Species)
            .filter(Species.alias.like(f"%{name}%"), Species.status == 1)
            .first()
        )
    if not sp:
        # RAG 兜底：名称本身语义检索
        vec = await embed_async(name, text_type="query")
        hits = search(vec, top_k=1)
        if hits:
            sp = db.query(Species).filter(Species.id == hits[0]["species_id"]).first()

    if not sp:
        raise HTTPException(status_code=404, detail="未找到该物种")

    images = db.query(SpeciesImage).filter(SpeciesImage.species_id == sp.id).all()
    detail = _detail(sp, images)
    cache.set_json(key, detail, ttl=3600)
    return detail

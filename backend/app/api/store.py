"""功能3：附近宠物店（仅展示）。"""
from math import asin, cos, radians, sin, sqrt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import PetStore, StorePet
from app.services import cache

router = APIRouter(prefix="/stores", tags=["stores"])


def haversine(lng1: float, lat1: float, lng2: float, lat2: float) -> float:
    """两点球面距离（米）。"""
    lng1, lat1, lng2, lat2 = map(radians, [lng1, lat1, lng2, lat2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    return 2 * 6371000 * asin(sqrt(a))


@router.get("/nearby")
async def nearby(lng: float, lat: float, r: float = 5000, db: Session = Depends(get_db)):
    key = f"store:geo:{lng:.4f}:{lat:.4f}:{r}"
    cached = cache.get_json(key)
    if cached:
        return cached

    # 经纬度范围粗筛
    dlat = r / 111000.0
    dlng = r / (111000.0 * cos(radians(lat))) if cos(radians(lat)) else 0.001
    stores = (
        db.query(PetStore)
        .filter(
            PetStore.status == 1,
            PetStore.latitude.between(lat - dlat, lat + dlat),
            PetStore.longitude.between(lng - dlng, lng + dlng),
        )
        .all()
    )

    result = []
    for s in stores:
        dist = haversine(lng, lat, float(s.longitude), float(s.latitude))
        if dist <= r:
            result.append({
                "id": s.id,
                "name": s.name,
                "address": s.address,
                "distance": round(dist),
                "rating": float(s.rating),
                "cover_url": s.cover_url,
            })
    result.sort(key=lambda x: x["distance"])
    cache.set_json(key, result, ttl=300)
    return result


@router.get("/all")
async def all_stores(db: Session = Depends(get_db)):
    """列出全部店铺（不做距离筛选，避免定位地区空白）。"""
    key = "store:all"
    cached = cache.get_json(key)
    if cached:
        return cached

    stores = (
        db.query(PetStore)
        .filter(PetStore.status == 1)
        .order_by(PetStore.id)
        .all()
    )
    result = [
        {
            "id": s.id,
            "name": s.name,
            "address": s.address,
            "longitude": float(s.longitude),
            "latitude": float(s.latitude),
            "phone": s.phone,
            "rating": float(s.rating),
            "business_hours": s.business_hours,
            "cover_url": s.cover_url,
        }
        for s in stores
    ]
    cache.set_json(key, result, ttl=600)
    return result


@router.get("/{store_id}")
async def detail(store_id: int, db: Session = Depends(get_db)):
    key = f"store:{store_id}"
    cached = cache.get_json(key)
    if cached:
        return cached

    s = db.query(PetStore).filter(PetStore.id == store_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="店铺不存在")

    pets = (
        db.query(StorePet)
        .filter(StorePet.store_id == store_id, StorePet.status == 1)
        .all()
    )
    detail = {
        "id": s.id,
        "name": s.name,
        "address": s.address,
        "longitude": float(s.longitude),
        "latitude": float(s.latitude),
        "phone": s.phone,
        "rating": float(s.rating),
        "business_hours": s.business_hours,
        "intro": s.intro,
        "cover_url": s.cover_url,
        "pets": [
            {
                "id": p.id,
                "pet_name": p.pet_name,
                "age": p.age,
                "gender": p.gender,
                "price": float(p.price),
                "image_urls": p.image_urls or [],
                "owner_comment": p.owner_comment,
            }
            for p in pets
        ],
    }
    cache.set_json(key, detail, ttl=600)
    return detail

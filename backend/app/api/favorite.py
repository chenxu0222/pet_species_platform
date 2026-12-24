"""收藏：列表 / 添加 / 取消。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Favorite, Species, StorePet
from app.schemas import FavoriteCreate

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("")
async def list_fav(
    user_id: int = Depends(get_current_user), db: Session = Depends(get_db)
):
    favs = (
        db.query(Favorite)
        .filter(Favorite.user_id == user_id)
        .order_by(Favorite.id.desc())
        .all()
    )
    result = []
    for f in favs:
        item = {"id": f.id, "target_type": f.target_type, "target_id": f.target_id}
        if f.target_type == 1:
            sp = db.query(Species).filter(Species.id == f.target_id).first()
            if sp:
                item["name"] = sp.species_name
                item["image_url"] = sp.image_url
                item["category"] = sp.category
        else:
            p = db.query(StorePet).filter(StorePet.id == f.target_id).first()
            if p:
                item["name"] = p.pet_name
                item["image_url"] = (p.image_urls or [""])[0] if p.image_urls else ""
        result.append(item)
    return result


@router.post("")
async def add_fav(
    req: FavoriteCreate,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exist = (
        db.query(Favorite)
        .filter(
            Favorite.user_id == user_id,
            Favorite.target_type == req.target_type,
            Favorite.target_id == req.target_id,
        )
        .first()
    )
    if exist:
        return {"ok": True, "duplicate": True}
    db.add(Favorite(user_id=user_id, target_type=req.target_type, target_id=req.target_id))
    db.commit()
    return {"ok": True, "duplicate": False}


@router.delete("/{target_type}/{target_id}")
async def del_fav(
    target_type: int,
    target_id: int,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    fav = (
        db.query(Favorite)
        .filter(
            Favorite.user_id == user_id,
            Favorite.target_type == target_type,
            Favorite.target_id == target_id,
        )
        .first()
    )
    if fav:
        db.delete(fav)
        db.commit()
    return {"ok": True}

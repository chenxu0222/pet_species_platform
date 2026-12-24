"""功能1：图片上传 + 识别（两步：先 upload 拿 image_id，再 recognize 流式）。"""
import hashlib
import json
import os
import time

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import RecognitionLog, Species
from app.schemas import RecognizeRequest
from app.services import cache
from app.services.embedding import embed_async
from app.services.chains import recognize_chain
from app.services.llm import recognize_image
from app.services.rag import search

router = APIRouter(tags=["recognize"])


def _sse(obj: dict) -> str:
    return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"


def _img_path(image_id: str) -> str:
    return os.path.join(settings.upload_dir, f"{image_id}.jpg")


@router.post("/upload")
async def upload(
    file: UploadFile = File(...), user_id: int = Depends(get_current_user)
):
    """上传图片，返回 image_id（md5）供 recognize 使用。"""
    data = await file.read()
    if not data:
        return {"error": "空文件"}
    md5 = hashlib.md5(data).hexdigest()
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(_img_path(md5), "wb") as f:
        f.write(data)
    return {"image_id": md5, "image_url": f"/static/{md5}.jpg"}


@router.post("/recognize")
async def recognize(
    req: RecognizeRequest,
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    path = _img_path(req.image_id)
    if not os.path.exists(path):
        return StreamingResponse(
            iter([_sse({"type": "error", "message": "图片不存在，请重新上传"})]),
            media_type="text/event-stream",
        )
    with open(path, "rb") as f:
        data = f.read()
    md5 = req.image_id
    start = time.time()

    async def gen():
        # 1) 视觉识别（缓存重复图）
        rec = cache.get_json(f"recog:{md5}")
        if rec is None:
            rec = await recognize_image(data)
            cache.set_json(f"recog:{md5}", rec, ttl=86400)

        species_name = rec.get("species_name", "") or "未知品种"
        features = rec.get("features", "")
        confidence = rec.get("confidence", 0.0)
        yield _sse({
            "type": "recognition",
            "species": species_name,
            "features": features,
            "confidence": confidence,
        })

        # 2) RAG 检索
        query = f"{species_name} {features}".strip()
        vec = await embed_async(query, text_type="query")
        hits = search(vec, top_k=settings.rag_top_k)

        # 3) 回表拿结构化字段
        hit_species_ids = list(dict.fromkeys(h["species_id"] for h in hits))
        rag_text = "\n\n".join(h["text"] for h in hits) or "（知识库暂无该物种资料）"

        # 4) 用 LangChain 链流式生成（检索结果经 PromptTemplate 拼装）
        async for delta in recognize_chain.astream({
            "species": species_name,
            "features": features or "未知",
            "rag_text": rag_text,
        }):
            yield _sse({"type": "text", "delta": delta})

        primary_id = hit_species_ids[0] if hit_species_ids else None
        cost_ms = int((time.time() - start) * 1000)
        yield _sse({"type": "done", "species_id": primary_id, "cost_ms": cost_ms})

        db.add(RecognitionLog(
            user_id=user_id, image_url=f"/static/{md5}.jpg", image_md5=md5,
            recognized_species=species_name, confidence=confidence,
            rag_ids=hit_species_ids, cost_ms=cost_ms,
        ))
        db.commit()

    return StreamingResponse(gen(), media_type="text/event-stream")

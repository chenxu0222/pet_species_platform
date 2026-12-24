# -*- coding: utf-8 -*-
"""RAG 离线建库：物种富文本 → 百炼 text-embedding-v3 → RedisSearch。

用法（先跑 seed_data.py 灌数据）：
    python -m scripts.build_rag
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import SessionLocal
from app.models import RagChunk, Species
from app.services.embedding import embed
from app.services.rag import ensure_index, index_chunk

# 字段 -> 中文标签（拼进 chunk 文本，增强检索上下文）
FIELD_LABELS = [
    ("appearance_desc", "外貌特点"),
    ("characteristics", "性格特点"),
    ("habits", "生活习性"),
    ("suitable_owner", "适合人群"),
    ("care_tips", "饲养注意事项"),
]


def build() -> None:
    ensure_index()
    db = SessionLocal()
    try:
        species_list = db.query(Species).filter(Species.status == 1).all()
        total_chunks = 0
        for sp in species_list:
            for field, label in FIELD_LABELS:
                content = getattr(sp, field, "") or ""
                if not content.strip():
                    continue
                chunk_text = f"{sp.species_name}的{label}：{content}"

                # 1) 先落库拿自增 id
                rec = RagChunk(
                    species_id=sp.id,
                    chunk_type=field,
                    chunk_text=chunk_text,
                    redis_key=None,
                    chunk_index=0,
                )
                db.add(rec)
                db.flush()

                # 2) 向量化 + 写入 RedisSearch
                redis_key = f"rag:{rec.id}"
                vec = embed(chunk_text, text_type="document")
                index_chunk(redis_key, sp.id, field, chunk_text, vec)

                # 3) 回填 redis_key
                rec.redis_key = redis_key
                total_chunks += 1
                print(f"  [{sp.species_name}] {label} -> {redis_key}")

        db.commit()
        print(f"完成：共向量化 {total_chunks} 个 chunk")
    finally:
        db.close()


if __name__ == "__main__":
    build()

# -*- coding: utf-8 -*-
"""RAG 离线建库：物种富文本 → 百炼 text-embedding-v3 → Chroma。

用法（先跑 seed_data.py 灌数据）：
    python -m scripts.build_rag

幂等：按 (species_id, chunk_type) 复用已有 RagChunk 并 upsert 到 Chroma；
物种被删/字段被清空后遗留的旧 chunk 会被清理。可安全重复执行。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import SessionLocal
from app.models import RagChunk, Species
from app.services.embedding import embed
from app.services.rag import delete_chunk, ensure_collection, index_chunk

# 字段 -> 中文标签（拼进 chunk 文本，增强检索上下文）
FIELD_LABELS = [
    ("appearance_desc", "外貌特点"),
    ("characteristics", "性格特点"),
    ("habits", "生活习性"),
    ("suitable_owner", "适合人群"),
    ("care_tips", "饲养注意事项"),
]


def build() -> None:
    ensure_collection()
    db = SessionLocal()
    try:
        species_list = db.query(Species).filter(Species.status == 1).all()
        existing = {
            (r.species_id, r.chunk_type): r
            for r in db.query(RagChunk).all()
        }
        seen: set[tuple[int, str]] = set()
        total_chunks = 0

        for sp in species_list:
            for field, label in FIELD_LABELS:
                content = getattr(sp, field, "") or ""
                if not content.strip():
                    continue
                chunk_text = f"{sp.species_name}的{label}：{content}"
                key = (sp.id, field)
                seen.add(key)

                # 幂等：已有记录则复用 id，否则新建
                rec = existing.get(key)
                if rec is None:
                    rec = RagChunk(
                        species_id=sp.id,
                        chunk_type=field,
                        chunk_text=chunk_text,
                        chroma_id=None,
                        chunk_index=0,
                    )
                    db.add(rec)
                    db.flush()
                else:
                    rec.chunk_text = chunk_text

                # 向量化 + 写入 Chroma（id 复用 rag_chunks 自增 id）
                vec = embed(chunk_text, text_type="document")
                index_chunk(rec.id, sp.id, field, chunk_text, vec)

                rec.chroma_id = str(rec.id)
                total_chunks += 1
                print(f"  [{sp.species_name}] {label} -> chroma_id={rec.id}")

        # 清理：物种删除 / 字段清空 / 物种停用后遗留的旧 chunk
        stale = [rec for key, rec in existing.items() if key not in seen]
        for rec in stale:
            delete_chunk(rec.id)
            db.delete(rec)
        if stale:
            print(f"  清理过期 chunk：{len(stale)} 个")

        db.commit()
        print(f"完成：共向量化 {total_chunks} 个 chunk")
    finally:
        db.close()


if __name__ == "__main__":
    build()

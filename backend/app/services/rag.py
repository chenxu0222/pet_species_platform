"""RedisSearch 向量库：索引创建 + 写入 + KNN 检索。"""
import numpy as np
from redis.commands.search.field import (
    NumericField, TagField, TextField, VectorField,
)
from redis.commands.search.indexDefinition import IndexDefinition, IndexType
from redis.commands.search.query import Query

from app.config import settings
from app.db import redis_client


def ensure_index() -> None:
    """若索引不存在则创建（HNSW，COSINE，1536 维）。"""
    try:
        redis_client.ft(settings.rag_index).info()
        return
    except Exception:
        pass

    schema = (
        TextField("text"),
        NumericField("species_id"),
        TagField("chunk_type"),
        VectorField(
            "embedding",
            "HNSW",
            {
                "TYPE": "FLOAT32",
                "DIM": settings.embedding_dim,
                "DISTANCE_METRIC": "COSINE",
                "INITIAL_CAP": 2000,
                "M": 16,
                "EF_CONSTRUCTION": 200,
            },
        ),
    )
    redis_client.ft(settings.rag_index).create_index(
        schema,
        definition=IndexDefinition(prefix=[settings.rag_doc_prefix]),
    )


def _vec_bytes(embedding: list[float]) -> bytes:
    return np.array(embedding, dtype=np.float32).tobytes()


def index_chunk(
    redis_key: str, species_id: int, chunk_type: str, text: str, embedding: list[float]
) -> None:
    """写入一条向量文档（HSET 到 rag:* 前缀 key）。"""
    redis_client.hset(
        redis_key,
        mapping={
            "text": text,
            "species_id": species_id,
            "chunk_type": chunk_type,
            "embedding": _vec_bytes(embedding),
        },
    )


def search(embedding: list[float], top_k: int | None = None) -> list[dict]:
    """KNN 检索，返回 [{species_id, chunk_type, text, score}]（score 升序=越相似）。"""
    top_k = top_k or settings.rag_top_k
    q = (
        Query(f"(*)=>[KNN {top_k} @embedding $vec AS score]")
        .return_fields("species_id", "chunk_type", "text", "score")
        .sort_by("score")
        .dialect(2)
    )
    res = redis_client.ft(settings.rag_index).search(
        q, query_params={"vec": _vec_bytes(embedding)}
    )
    return [
        {
            "species_id": int(d.species_id),
            "chunk_type": d.chunk_type,
            "text": d.text,
            "score": float(d.score),
        }
        for d in res.docs
    ]

"""Chroma 向量库：集合初始化 + 写入 + 检索。

向量本体改为本地持久化的 Chroma（PersistentClient），落盘到
settings.chroma_persist_dir，不再依赖 RedisSearch。检索返回的
score 为余弦距离（1 - 余弦相似度），值越小越相似。
"""
from __future__ import annotations

import os

import chromadb

from app.config import settings

# 关闭 Chroma 遥测，避免向外部上报使用情况
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

_client: chromadb.PersistentClient | None = None
_collection = None


def _get_collection():
    """懒加载 Chroma 集合（进程内单例，避免每次请求重建客户端）。"""
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        _collection = _client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def ensure_collection() -> None:
    """初始化集合（若不存在则创建）。"""
    _get_collection()


def index_chunk(
    chunk_id: int, species_id: int, chunk_type: str, text: str, embedding: list[float]
) -> None:
    """写入（upsert）一条向量文档，id 复用数据库 RagChunk 自增 id。"""
    coll = _get_collection()
    coll.upsert(
        ids=[str(chunk_id)],
        embeddings=[embedding],
        metadatas=[{"species_id": species_id, "chunk_type": chunk_type}],
        documents=[text],
    )


def delete_chunk(chunk_id: int) -> None:
    """从 Chroma 删除一条向量文档（存在则删，不存在忽略）。"""
    coll = _get_collection()
    coll.delete(ids=[str(chunk_id)])


def search(embedding: list[float], top_k: int | None = None) -> list[dict]:
    """KNN 检索，返回 [{species_id, chunk_type, text, score}]（score 升序=越相似）。"""
    top_k = top_k or settings.rag_top_k
    coll = _get_collection()
    res = coll.query(
        query_embeddings=[embedding],
        n_results=top_k,
        include=["metadatas", "documents", "distances"],
    )

    metadatas = (res.get("metadatas") or [[]])[0]
    documents = (res.get("documents") or [[]])[0]
    distances = (res.get("distances") or [[]])[0]

    hits = []
    for meta, text, dist in zip(metadatas, documents, distances):
        hits.append(
            {
                "species_id": int(meta["species_id"]),
                "chunk_type": meta["chunk_type"],
                "text": text,
                "score": float(dist),
            }
        )
    return hits

"""阿里云百炼 text-embedding-v3 向量化（含 LangChain Embeddings 接口）。"""
import asyncio

import dashscope
from dashscope import TextEmbedding
from langchain_core.embeddings import Embeddings

from app.config import settings

# 显式注入 API key：dashscope 在 import 时即读取环境变量，此时 .env 可能尚未加载，
# 故在此强制写入，确保 build_rag / 在线检索等所有路径都能取到 key。
dashscope.api_key = settings.dashscope_api_key


def embed(text: str, text_type: str = "query") -> list[float]:
    """同步向量化。text_type: query / document。"""
    resp = TextEmbedding.call(
        model=settings.embedding_model,
        input=text,
        text_type=text_type,
        dimension=settings.embedding_dim,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"embedding 失败: {resp.code} {resp.message}")
    return resp.output["embeddings"][0]["embedding"]


async def embed_async(text: str, text_type: str = "query") -> list[float]:
    """异步包装（dashscope 为同步 SDK，放入线程池避免阻塞事件循环）。"""
    return await asyncio.to_thread(embed, text, text_type)


class DashScopeV3Embeddings(Embeddings):
    """百炼 text-embedding-v3 的 LangChain Embeddings 封装（query/document 分型）。"""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [embed(t, "document") for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return embed(text, "query")


# LangChain 接口实例（供 Retriever / 链使用）
embeddings = DashScopeV3Embeddings()

"""全局配置：从环境变量读取。API key 延迟到实际调用时才校验。"""
import os
from dataclasses import dataclass
from pathlib import Path

# 自动加载 backend/.env（相对本文件路径，不依赖启动 cwd）；未安装 dotenv 时跳过
try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

# backend 目录（用于把相对路径锚定到固定位置，避免受启动 cwd 影响）
_BACKEND_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    # MySQL（连接串含密码，禁止硬编码，须通过环境变量或 backend/.env 提供）
    mysql_dsn: str = os.getenv("MYSQL_DSN", "")

    # Redis（仅用于 token / 结果缓存，不再承载向量）
    redis_url: str = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

    # 阿里云百炼（text-embedding-v3）
    dashscope_api_key: str = os.getenv("DASHSCOPE_API_KEY", "")
    embedding_model: str = "text-embedding-v3"
    embedding_dim: int = 1024

    # DeepSeek
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = "https://api.deepseek.com"
    vision_model: str = "deepseek-v4-flash-vision-exp"  # 图片识别
    chat_model: str = "deepseek-chat"                   # 生成/流式
    reasoner_model: str = "deepseek-reasoner"           # 复杂推理可选

    # 微信小程序
    wx_appid: str = os.getenv("WX_APPID", "")
    wx_secret: str = os.getenv("WX_SECRET", "")

    # Chroma 向量库（本地持久化，替代 RedisSearch）
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", str(_BACKEND_DIR / "chroma"))
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "species_chunks")

    # 检索
    rag_top_k: int = 5
    describe_top_k: int = 8

    # OSS（可选，图片上传）
    oss_bucket: str = os.getenv("OSS_BUCKET", "")
    oss_endpoint: str = os.getenv("OSS_ENDPOINT", "")

    # 本地图片上传目录（未配置 OSS 时使用）
    upload_dir: str = os.getenv("UPLOAD_DIR", "./uploads")

    # LangSmith 可观测（可选，配置了 API key 才启用 tracing）
    langsmith_api_key: str = os.getenv("LANGSMITH_API_KEY", "")
    langsmith_project: str = os.getenv("LANGSMITH_PROJECT", "pet-species-platform")


settings = Settings()

# LangSmith tracing 必须在 import langchain 之前设置环境变量；
# 仅当配置了 API key 时才启用，避免未配置时 LangChain 报错。
if settings.langsmith_api_key:
    os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project

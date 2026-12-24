"""DeepSeek 调用（LangChain 封装）：视觉识别 + 生成模型实例。"""
import base64
import json

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from app.config import settings

# 视觉模型（多模态识别，低温 + 强制 JSON 输出）
vision_llm = ChatOpenAI(
    model=settings.vision_model,
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
    temperature=0,
    model_kwargs={"response_format": {"type": "json_object"}},
)

# 文本模型（生成，默认流式）
chat_llm = ChatOpenAI(
    model=settings.chat_model,
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
    temperature=0.7,
    streaming=True,
)

VISION_PROMPT = (
    "识别图中宠物（猫或狗）的物种/品种。只输出严格 JSON，不要多余文字：\n"
    '{"species_name":"品种名，如英国短毛猫","category":"猫|狗",'
    '"features":"关键外貌特征（毛色/毛长/体型/耳型/脸型等，一句话）",'
    '"confidence":0.0}'
)


async def recognize_image(image_bytes: bytes) -> dict:
    """用 deepseek-v4-flash-vision-exp 识别图片物种。"""
    b64 = base64.b64encode(image_bytes).decode()
    msg = HumanMessage(
        content=[
            {"type": "text", "text": VISION_PROMPT},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
            },
        ]
    )
    resp = await vision_llm.ainvoke([msg])
    raw = resp.content or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"species_name": "", "category": "", "features": raw, "confidence": 0.0}

"""LCEL 链：用 LangChain 表达式语言把 prompt | llm | parser 串成链。"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.services.llm import chat_llm

# ---- 识别后的生成链（流式） ----
RECOGNIZE_TEMPLATE = """你是资深宠物专家。用户上传了一张宠物图片，视觉识别结果如下：
- 物种：{species}
- 关键外貌特征：{features}

以下是从知识库检索到的相关物种资料：
{rag_text}

请用通俗易懂的中文，按以下结构分段介绍这只宠物：
【物种简介】【外貌特点】【性格习性】【适合人群】【饲养注意事项】
若识别结果可能不唯一，请补充说明容易混淆的相似品种。"""

recognize_chain = (
    ChatPromptTemplate.from_template(RECOGNIZE_TEMPLATE)
    | chat_llm
    | StrOutputParser()
)

# ---- 外貌描述 → 关键词提炼链（强制 JSON） ----
DESCRIBE_TEMPLATE = '''用户用自然语言描述了一只宠物外貌："{description}"。
请提炼出用于检索的关键词，并判断它是猫还是狗。只输出严格 JSON：
{{"keywords":"","category":"猫|狗|不确定"}}'''

describe_chain = (
    ChatPromptTemplate.from_template(DESCRIBE_TEMPLATE)
    | chat_llm.bind(temperature=0.3, response_format={"type": "json_object"})
    | StrOutputParser()
)

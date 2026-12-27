# -*- coding: utf-8 -*-
"""RAGAS 离线评测：对「检索 + 生成」管线打分。

指标：
  - faithfulness       生成答案是否忠于检索到的上下文（需要 LLM）
  - answer_relevancy   答案与问题的相关性（需要 LLM + embedding）
  - context_precision  检索出的上下文排序是否精准（需要 LLM + reference）
  - context_recall     上下文是否覆盖参考答案要点（需要 LLM + reference）

用法（先 seed_data 灌数据、build_rag 建库）：
    python -m scripts.eval_ragas
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_openai import ChatOpenAI

from app.config import settings
from app.services.chains import qa_chain
from app.services.embedding import embed_async, embeddings
from app.services.rag import search

# 评测用 LLM：关闭流式、低温，保证 RAGAS 内部多次调用稳定
eval_llm = ChatOpenAI(
    model=settings.chat_model,
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
    temperature=0,
    streaming=False,
)

# ---- 测试集：问题 + 参考答案（与 seed_data.py 的物种内容对应） ----
TEST_SET = [
    {
        "question": "英国短毛猫的外貌有什么特点？",
        "reference": "英国短毛猫体态圆润敦实，被毛短而浓密呈绒毛质感，常见蓝灰色、蓝白、银渐层等毛色，大圆脸、大而圆的眼睛，四肢粗短。",
    },
    {
        "question": "布偶猫适合什么样的主人饲养？",
        "reference": "布偶猫性格温顺黏人、忍耐力极强，适合居家时间较多、喜欢黏人伴侣猫的主人，对老人和安静家庭尤其合适。",
    },
    {
        "question": "西伯利亚雪橇犬掉毛严重吗？日常要注意什么？",
        "reference": "西伯利亚雪橇犬被毛厚实双层，掉毛严重，换季需勤梳；精力极其旺盛需高强度运动，否则容易拆家。",
    },
    {
        "question": "饲养边境牧羊犬需要什么样的条件？",
        "reference": "边境牧羊犬智商极高、精力极其旺盛，需要大量运动和精神刺激，适合有经验、时间充裕、能提供大量运动的主人，不适合懒人。",
    },
    {
        "question": "柯基犬为什么要注意脊椎和体重？",
        "reference": "威尔士柯基犬腿短身长，短腿易有脊椎问题，应避免频繁上下楼梯和跳跃，并注意控制体重。",
    },
    {
        "question": "波斯猫的日常护理要注意什么？",
        "reference": "波斯猫长毛需每日梳理防打结，扁脸易流泪需定期清洁眼部。",
    },
    {
        "question": "暹罗猫的性格怎么样？",
        "reference": "暹罗猫聪明活泼、爱交流、叫声响亮，非常黏人，对主人忠诚，精力旺盛，需要陪伴，不适合长期不在家的主人。",
    },
]


async def _build_sample(item: dict) -> dict:
    """对单条问题跑「检索 + 生成」，产出 RAGAS 需要的字段。"""
    vec = await embed_async(item["question"], text_type="query")
    hits = search(vec, top_k=settings.rag_top_k)
    contexts = [h["text"] for h in hits]
    context_text = "\n\n".join(contexts)
    answer = await qa_chain.ainvoke(
        {"context": context_text, "question": item["question"]}
    )
    return {
        "user_input": item["question"],
        "reference": item["reference"],
        "response": answer,
        "retrieved_contexts": contexts,
    }


async def main() -> None:
    from ragas import EvaluationDataset, evaluate
    from ragas.dataset_schema import SingleTurnSample
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import (
        answer_relevancy,
        context_precision,
        context_recall,
        faithfulness,
    )

    print(f"共 {len(TEST_SET)} 条测试样本，开始检索 + 生成……")
    rows = []
    for i, item in enumerate(TEST_SET, 1):
        row = await _build_sample(item)
        rows.append(row)
        print(f"  [{i}/{len(TEST_SET)}] {item['question']}")

    samples = [
        SingleTurnSample(
            user_input=r["user_input"],
            reference=r["reference"],
            response=r["response"],
            retrieved_contexts=r["retrieved_contexts"],
        )
        for r in rows
    ]
    dataset = EvaluationDataset(samples=samples)

    print("运行 RAGAS 指标计算……")
    result = evaluate(
        dataset=dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
        llm=LangchainLLMWrapper(eval_llm),
        embeddings=LangchainEmbeddingsWrapper(embeddings),
    )

    df = result.to_pandas()
    print("\n===== RAGAS 评测结果 =====")
    print(df.to_string(index=False))
    print("\n===== 均值 =====")
    for col in (
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ):
        if col in df.columns:
            print(f"  {col}: {df[col].mean():.4f}")

    out = Path(__file__).resolve().parent.parent / "ragas_result.json"
    df.to_json(str(out), orient="records", force_ascii=False, indent=2)
    print(f"\n结果已保存到 {out}")


if __name__ == "__main__":
    asyncio.run(main())

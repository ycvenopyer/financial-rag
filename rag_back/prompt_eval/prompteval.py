# eval/prompt_eval/prompteval.py
from ragas import evaluate
from ragas.metrics import (
    Faithfulness,           # 答案是否忠实于上下文
    ResponseRelevancy,       # 答案是否直接回答问题
    AnswerCorrectness,     # 答案与GT的事实一致性
    AnswerSimilarity,      # 答案与GT的语义相似度
    ContextPrecision,      # 检索上下文是否精准
    ContextRecall,         # 检索上下文是否覆盖GT
    ContextRelevance,      # 上下文与问题的相关性
    ContextEntityRecall,   # 上下文是否包含GT中的关键实体
    LLMContextRecall,
    FactualCorrectness,
)
from langchain_community.embeddings import ZhipuAIEmbeddings
from langchain_community.chat_models import ChatZhipuAI
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas import EvaluationDataset
from rag_app.apikey import ZHIPU_API_KEY
from typing import List

# 运行时可以使用自己的api-key
llm = ChatZhipuAI(api_key='344896a860994e5289586c9db9c54bff.k4LP7Vr1Bc7dI6VO', model='glm-4-flash')
llm_v = LangchainLLMWrapper(llm)

ebd = ZhipuAIEmbeddings(api_key='344896a860994e5289586c9db9c54bff.k4LP7Vr1Bc7dI6VO')
ebd_v = LangchainEmbeddingsWrapper(ebd)

# 默认指标，可根据需要调整
default_metrics_used = [
    LLMContextRecall(),
    Faithfulness(),
    FactualCorrectness(),
    ResponseRelevancy(),
    AnswerCorrectness(),
    AnswerSimilarity(),
    ContextPrecision(),
    ContextRecall(),
    ContextRelevance(),
    ContextEntityRecall()
]

def promptevaluate(query: List[str], relevant: List[List[str]], response: List[str], reference: List[str], metrics_used=default_metrics_used):
    dataset = []
    for x, y, m, n in zip(query, relevant, response, reference):
        dataset.append({
            "user_input": x,
            "retrieved_contexts": y,
            "response": m,
            "reference": n
        })
    dataset = EvaluationDataset.from_list(dataset)
    return evaluate(dataset=dataset, metrics=metrics_used, embeddings=ebd_v, llm=llm_v)
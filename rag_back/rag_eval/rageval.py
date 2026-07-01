from ragas import evaluate
from ragas.metrics import LLMContextRecall, Faithfulness, FactualCorrectness
from langchain_community.embeddings import ZhipuAIEmbeddings
from langchain_community.chat_models import ChatZhipuAI
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas import EvaluationDataset
from rag_app.apikey import ZHIPU_API_KEY
from typing import List
import pandas as pd
from ast import literal_eval
import os

# 运行时可以使用自己的api-key
llm=ChatZhipuAI(zhipuai_api_key=ZHIPU_API_KEY, model='glm-4-flash')
llm_v=LangchainLLMWrapper(llm)

ebd=ZhipuAIEmbeddings(api_key=ZHIPU_API_KEY)
ebd_v=LangchainEmbeddingsWrapper(ebd)

metrics_used=[LLMContextRecall(),Faithfulness(),FactualCorrectness()]


# 使用自定义大模型进行评估
def ragasevaluate(query:List[str],relevant:List[List[str]],response:List[str],reference:List[str]):
    dataset=[]
    for x,y,m,n in zip(query,relevant,response,reference):
        dataset.append({
                "user_input":x,
                "retrieved_contexts":y,
                "response":m,
                "reference":n
            })
    dataset=EvaluationDataset.from_list(dataset)
    return evaluate(dataset=dataset,metrics=metrics_used,embeddings=ebd_v,llm=llm_v)

# 新评估函数，传入一个data
def ragasevaluateWithList(dataList:List[dict]):
    dataset=EvaluationDataset.from_list(dataList)
    return evaluate(dataset=dataset,metrics=metrics_used,embeddings=ebd_v,llm=llm_v)

# 解析输入的文件内容
def ragevalFileProcess(filePath):
    extn=os.path.splitext(filePath)[1].lower()
    if extn=='.csv':
        infile=pd.read_csv(filePath)
    elif extn in ('.xls','.xlsx','.xlsm','.xlsb'):
        infile=pd.read_excel(filePath)
    fcolumns=['user_input','retrieved_contexts','response','reference']
    infile.columns=fcolumns
    infile['retrieved_contexts']=infile['retrieved_contexts'].apply(literal_eval)
    return infile.to_dict(orient='records')
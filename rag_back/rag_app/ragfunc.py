from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.chat_models import ChatZhipuAI
from langchain.schema import HumanMessage
from langchain.retrievers import EnsembleRetriever
from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from typing import List, Tuple, Dict, Optional
import numpy as np
from rag_app.report import generate_pdf
from rag_app.apikey import ZHIPU_API_KEY

db_configs = [
    {
        "name": "finance_book",
        "path": "faiss_bge_db_finance_book",
        "weight": 1.0
    },
    {
        "name": "eastmoney_report",
        "path": "faiss_bge_db_eastmoney_report",
        "weight": 1.0
    },
    {
        "name": "webnews",
        "path": "faiss_bge_db_webnews",
        "weight": 1.0
    }
]


# RAG检索：包含检索优化和生成优化
class RAGRetriever:
    def __init__(self, db_configs: List[Dict] = db_configs):
        # 初始化与数据库创建时完全一致的嵌入模型
        self.databases = {}
        self.default_embeddings = HuggingFaceEmbeddings(
            model_name="rag_app/bge-large-zh-v1.5",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
         
        # 加载所有配置的数据库
        for config in db_configs:
            name = config["name"]
            path = config["path"]
            weight = config.get("weight", 1.0)  # 默认权重为1.0
            
            # 使用配置的嵌入模型或默认模型
            embeddings = self._get_embeddings(config)
            
            # 加载FAISS数据库
            vector_db = FAISS.load_local(
                folder_path=path,
                embeddings=embeddings,
                allow_dangerous_deserialization=True
            )
            
            self.databases[name] = {
                "db": vector_db,
                "weight": weight,
                "embeddings": embeddings
            }
        
    def _get_embeddings(self, config):
        """获取数据库特定的嵌入模型或默认模型"""
        if "embeddings" in config:
            # 可以为不同数据库配置不同的嵌入模型
            return HuggingFaceEmbeddings(
                model_name=config["embeddings"].get("model_name", "rag_app/bge-large-zh-v1.5"),
                model_kwargs=config["embeddings"].get("model_kwargs", {"device": "cpu"}),
                encode_kwargs=config["embeddings"].get("encode_kwargs", {"normalize_embeddings": True})
            )
        return self.default_embeddings
    
    def retrieve(self, query: str, top_k: int = 5, db_names: List[str] = None) -> List[Dict]:
        """
        从多个数据库检索与查询最相关的文档，并返回它们的文本。

        参数:
        query (str): 查询字符串。
        top_k (int): 返回的文档数量。

        返回:
        List[str]: 包含文档文本的字符串列表。
        """
        """
        docs = self.vector_db.similarity_search(query, k=top_k)

        return [{"content": doc.page_content,
                 "metadata":doc.metadata,
                 "source":doc.metadata.get("source","unknown")} for doc in docs]
        """
        if db_names is None:
            db_names = list(self.databases.keys())
            
        # 从每个数据库检索文档
        all_results = []
        for db_name in db_names:
            db_info = self.databases[db_name]
            db = db_info["db"]
            weight = db_info["weight"]
            
            # 执行检索
            docs = db.similarity_search_with_score(query, k=top_k)
            
            # 添加数据库来源和应用权重
            for doc, score in docs:
                all_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "source": doc.metadata.get("source", db_name),
                    "original_score": score,
                    "weighted_score": score * weight,
                    "database": db_name
                })
        
        # 按加权分数排序并返回前k个结果
        sorted_results = sorted(all_results, key=lambda x: x["weighted_score"], reverse=False)
        # 只保留需要的字段
        final_results = [
            {
                "content": item["content"],
                "metadata": item["metadata"],
                "source": item["source"]
            }
            for item in sorted_results[:top_k]  # 取前top_k个结果
        ]

        return final_results  # 返回精简后的结果

    def retrieve_with_score(self, query: str, top_k: int = 5, score_threshold: float = 0.6, db_names: List[str] = None) -> List[Tuple[str, float]]:
        """
        带相似度分数的检索实现。

        参数:
        query (str): 查询字符串。
        top_k (int): 返回的文档数量。
        score_threshold (float): 相似度得分阈值。

        返回:
        List[Tuple[str, float]]: 包含文档文本和相似度得分的元组列表。  
        """ 
        """
        docs_with_score = self.vector_db.similarity_search_with_score(query, k=top_k * 2)
        # 根据阈值得到检索信息
        filtered_docs = [(doc.page_content, score) for doc, score in docs_with_score if score > score_threshold]

        return filtered_docs[:top_k]
        """
        if db_names is None:
            db_names = list(self.databases.keys())
            
        # 从每个数据库检索文档
        all_results = []
        for db_name in db_names:
            db_info = self.databases[db_name]
            docs = db_info["db"].similarity_search_with_score(query, k=top_k)
            weight = db_info["weight"]

            for doc, score in docs:
                if score > score_threshold:
                    all_results.append((doc.page_content, score * weight))
        
        # 按加权分数排序并返回前k个结果
        sorted_results = sorted(all_results, key=lambda x: x[1], reverse=False)

        return sorted_results[:top_k]  # 返回精简后的结果
        
    # 混合检索
    def hybrid_retrieve(self, query: str, top_k: int = 5, method:str = "mmr", diversity:float = 0.5, db_names: List[str] = None) -> List[Dict]:
        """
        混合检索方法
        param method:mmr|similarity|ensemble|...
        """
        if db_names is None:
            db_names = list(self.databases.keys())
        
        all_results = []
        for db_name in db_names:
            db_info = self.databases[db_name]
            db = db_info["db"]
            weight = db_info["weight"]
            
            if method == "mmr":
                docs = db.max_marginal_relevance_search(query, k=top_k, lambda_mult=diversity)
            else:
                docs = db.similarity_search(query, k=top_k)
            
            for doc in docs:
                all_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "source": doc.metadata.get("source", db_name),
                })

        return all_results[:top_k]
        
    # 上下文压缩检索
    def contextual_compress(self, query: str, top_k: int = 5, api_key:str = "", db_names: List[str] = None) -> List[Dict]:
        # 初始化LLMChainExtractor
        if db_names is None:
            db_names = list(self.databases.keys())
        
        # 从每个数据库检索初始文档
        initial_docs = []
        for db_name in db_names:
            db_info = self.databases[db_name]
            db = db_info["db"]
            
            # 从当前数据库检索文档
            docs = db.similarity_search(query, k=top_k)
            
            # 添加数据库来源信息
            for doc in docs:
                doc.metadata["database"] = db_name
                initial_docs.append(doc)
        
        # 如果没有检索到文档，直接返回
        if not initial_docs:
            return []
        
        # 初始化LLMChainExtractor（使用第一个数据库的配置，也可以配置为特定的压缩模型）
        llm_chain_extractor = LLMChainExtractor(
            llm=ChatZhipuAI(
                zhipuai_api_key=api_key,
                model="glm-4-flash"
            ),
            max_chunk_overlap=200,
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # 创建一个临时的合并检索器
        class MergedRetriever:
            def __init__(self, docs):
                self.docs = docs
                
            def get_relevant_documents(self, query):
                return self.docs
        
        # 执行上下文压缩
        compression_retriever = ContextualCompressionRetriever(
            retriever=MergedRetriever(initial_docs),
            document_compressor=llm_chain_extractor
        )
        
        # 获取压缩后的文档
        compressed_docs = compression_retriever.get_relevant_documents(query)
        
        # 格式化结果
        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
                "source": doc.metadata.get("source", doc.metadata.get("database", "unknown"))
            }
            for doc in compressed_docs
        ]
  
        
# RAG生成器
class RAGGenerator():
    def __init__(self, retriever: RAGRetriever, api_key: Optional[str] = None):
        self.retriever = retriever
        if api_key is None:
            api_key = ZHIPU_API_KEY
        self.llm = self.__init_llm(api_key)
        # self.prompt = hub.pull("rlm/rag-prompt-economic-zh")
        
    # 初始化LLM模型
    def __init_llm(self, api_key:str):
        return ChatZhipuAI(
                zhipuai_api_key=api_key,
                model='glm-4-flash'
            )
        
    # 基于相关性重排序
    def _rerank_documents(self, query: str, docs:List[Dict]) -> List[Dict]:
        cross_encoder = CrossEncoder("BAAI/bge-reranker-large")
        scores = cross_encoder.predict([(query, doc["content"]) for doc in docs])
        return [docs[i] for i in np.argsort(scores)]
        
    def generate_retrive(self,history:str, query:str) ->str:
        """使用LLM基于上下文历史和用户问题生成查询语句"""

        problem_prompt=f"请分析理解以下对话历史和最新问题，分析用户的实际想要了解的信息，将用户对上下文的指代替换成所指代的具体内容，\
                        仅生成一个独立的，不依赖对话历史内容的，包含用户所需的完整信息的，不含指代，简短的且可直接用于知识库相似度对比的查询语句（仅直接输出语句，不要输出额外的内容）。\n\n \
                        要求：1. 生成的语句完全基于问题本身，不依赖对话历史，禁止出现如“第三个特点”、“该技术”、“上述内容”等指代性词语，要将其按照历史上下文替换掉。\
                        2. 仅输出最核心的查询关键词或短语，格式如示例：IPO的定义；平安银行的股票代码；量化宽松的英文翻译；IPO的第二步骤审批阶段的注意事项。\
                        3. 下述的对话历史是从上到下按时间由远到近排列的，请优先参考最近的对话。\n\n\
                        [对话历史]\n\n{history}\n\n [最新问题]\n\n{query}  "
        retrive_problem=str(self.llm.invoke([HumanMessage(content=problem_prompt)]).content)

        return retrive_problem


    async def generate_response(self,history:str ,query: str, top_k: int = 5) -> Dict:
        """
        生成与查询最相关的文档的摘要。

        参数:
        query (str):用户查询
        top_k (int): 使用的前k个上下文
        generation_args:生成参数

        返回:
            {
                "response": 生成的回答,
                "contexts": 使用的上下文列表,
                "sources": 数据来源列表
            }
        """
        retrive_sentence=self.generate_retrive(history,query)
        contexts = self.retriever.retrieve(retrive_sentence, top_k = top_k)
        
        # 上下文预处理
        context_str = "\n".join([
            f"[知识库信息{i+1}]\n[来源]{ctx['source']}\n[文本内容]{ctx['content']}"
            for i, ctx in enumerate(contexts)
        ])

        # 返回 
        return {
            "response":str(self.llm.invoke([HumanMessage(content=f"你是一个为用户服务的金融知识助手，需要按照以下要求生成回答：\n\n \
请根据后文中的知识库信息以及历史对话中的信息，回答用户的问题。\n\n \
[知识库信息]\n\n{context_str} \n\n\
[历史对话]\n\n {history} \n\n \
[用户问题]\n\n {query} ")]).content),
            "contexts": [ctx["content"] for ctx in contexts],
            "sources": [ctx["source"] for ctx in contexts]
        }
        
    async def generate_report(self,history:str,query:str,top_k:int=20):
        # 信息检索
        retrive_sentence=self.generate_retrive(history,query)
        contexts = self.retriever.retrieve(retrive_sentence, top_k = top_k)
        
        # 上下文预处理
        context_str = "\n".join([
            f"[知识库信息{i+1}]\n[来源]{ctx['source']}\n[文本内容]{ctx['content']}"
            for i, ctx in enumerate(contexts)
        ])

        report_prompt=f"请依据以下知识库信息和用户问题和参考主题及其他信息，生成一份详细的报告，要求如下：\n\
1.使用markdown格式撰写，总字数应当超过3000字\n\
2.在报告中必要时应当对参考文本的引用有显著标注，且标注来源于第几个文本，报告中应当有参考文本的详细内容\n\
3.报告的结构应当尽可能清晰严谨，在必要时添加合适的标题\n\
4.应当对于报告中的每一条内容，可以结合其他来源信息进行详细地说明\n\
5.在文末列出所有参考文本来源，参考文本每一项应当占据一行\n\
{context_str}\n\
[参考主题]\n\
{retrive_sentence}\n\
[用户问题]\n\
{query}"
        report_context = str(self.llm.invoke([HumanMessage(content=report_prompt)]).content)
        file_name=generate_pdf(report_context)
        return {
            'response':file_name,
            "contexts":[ctx["content"] for ctx in contexts],
            "sources":[ctx["source"] for ctx in contexts]
        }

        
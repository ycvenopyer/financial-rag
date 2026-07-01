import os
import re
import shutil
from typing import List, Optional
from langchain_community.document_loaders import (
    TextLoader,
    PDFMinerLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader
)
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    HTMLHeaderTextSplitter
)
from langchain_core.documents import Document
from transformers import AutoTokenizer

# 需要额外下载的依赖库
# pip install pdfminer.six
# pip install unstructured
# pip install markdown


class VectorDBBuilder:
    def __init__(self, model_path: str = "bge-large-zh-v1.5", use_gpu: bool = True):
        self.model_path = model_path
        self.device = "cuda" if use_gpu else "cpu"
        self.embeddings = self._init_embeddings()
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)

    def _init_embeddings(self):
        """初始化嵌入模型"""
        return HuggingFaceEmbeddings(
            model_name=self.model_path,
            model_kwargs={"device": self.device},
            encode_kwargs={"normalize_embeddings": True}
        )

    def load_documents(self, folder_path: str) -> List[Document]:
        """加载多种格式的文档"""
        documents = []
        for root, _, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    if file.endswith(".pdf"):
                                loader = PDFMinerLoader(file_path)
                    elif file.endswith(".html") or file.endswith(".htm"):
                                loader = UnstructuredHTMLLoader(file_path)
                    elif file.endswith(".md"):
                                loader = UnstructuredMarkdownLoader(file_path)
                    elif file.endswith(".txt"):
                        loader = TextLoader(file_path, encoding='utf-8')

                    documents.extend(loader.load())
                except Exception as e:
                    print(f"Error loading file {file_path}: {str(e)}")
                    continue
        return documents

    def _split_by_headings(self, docs: List[Document]) -> List[Document]:
        """根据标题分割文档"""
        split_docs = []
        for doc in docs:
            content = doc.page_content
            metadata = doc.metadata

            # 尝试根据文件类型使用不同的分割器
            if doc.metadata.get('source', '').endswith('.md'):
                headers_to_split_on = [
                    ("#", "Header 1"),
                    ("##", "Header 2"),
                    ("###", "Header 3"),
                ]
                markdown_splitter = MarkdownHeaderTextSplitter(
                    headers_to_split_on=headers_to_split_on
                )
                split_docs.extend(markdown_splitter.split_text(content))
            elif doc.metadata.get('source', '').endswith(('.html', '.htm')):
                headers_to_split_on = [
                    ("h1", "Header 1"),
                    ("h2", "Header 2"),
                    ("h3", "Header 3"),
                ]
                html_splitter = HTMLHeaderTextSplitter(
                    headers_to_split_on=headers_to_split_on
                )
                split_docs.extend(html_splitter.split_text(content))
            else:
                # 对于非结构化文本，尝试识别标题
                heading_pattern = r'(?:\n|^)(#{1,3}\s+.+|\b(?:CHAPTER|SECTION)\b.+|\d+\.\d+.+)'
                parts = re.split(heading_pattern, content)
                if len(parts) > 1:
                    for i in range(1, len(parts), 2):
                        heading = parts[i].strip()
                        text = parts[i + 1] if i + 1 < len(parts) else ""
                        new_doc = Document(
                            page_content=f"{heading}\n{text}",
                            metadata=metadata.copy()
                        )
                        split_docs.append(new_doc)
                else:
                    split_docs.append(doc)
        return split_docs

    def _split_by_tokens(self, docs: List[Document], chunk_size: int = 500, chunk_overlap: int = 100) -> List[Document]:
        """按token数量分割文本"""
        split_docs = []
        for doc in docs:
            content = doc.page_content
            tokens = self.tokenizer.tokenize(content)

            start = 0
            while start < len(tokens):
                end = min(start + chunk_size, len(tokens))
                chunk_tokens = tokens[start:end]
                chunk_text = self.tokenizer.convert_tokens_to_string(chunk_tokens)

                new_doc = Document(
                    page_content=chunk_text,
                    metadata=doc.metadata.copy()
                )
                split_docs.append(new_doc)

                if end == len(tokens):
                    break
                start = end - chunk_overlap
        return split_docs

    def _split_by_special_chars(self, docs: List[Document]) -> List[Document]:
        """按特殊字符分割文本"""
        split_docs = []
        special_pattern = r'[\n•*\-→⇒→➔➜➝➞➟➠➡➢➣➤➥➦➧➨➩➪➫➬➭➮➯]+\s*'

        for doc in docs:
            content = doc.page_content
            parts = re.split(special_pattern, content)

            if len(parts) > 1:
                for part in parts:
                    if part.strip():
                        new_doc = Document(
                            page_content=part.strip(),
                            metadata=doc.metadata.copy()
                        )
                        split_docs.append(new_doc)
            else:
                split_docs.append(doc)
        return split_docs

    def process_documents(self, docs: List[Document]) -> List[Document]:
        """多阶段文档处理流程"""
        # 第一阶段：按标题分割
        docs = self._split_by_headings(docs)

        # 第二阶段：按特殊字符分割
        docs = self._split_by_special_chars(docs)

        # 第三阶段：按token数量分割
        docs = self._split_by_tokens(docs)

        # 添加/增强元数据
        for doc in docs:
            doc.metadata.update({
                "source": doc.metadata.get("source", "unknown"),
                "content_length": len(doc.page_content),
                "content_hash": hash(doc.page_content)
            })

        return docs

    def create_vector_db(self, folder_path: str, db_path: str = "faiss_bge_db") -> FAISS:
        """创建向量数据库"""
        # 清理现有数据库
        if os.path.exists(db_path):
            shutil.rmtree(db_path)

        # 加载文档
        documents = self.load_documents(folder_path)
        if not documents:
            raise ValueError("No documents found in the specified folder")

        # 处理文档
        processed_docs = self.process_documents(documents)

        # 创建向量数据库
        faiss_index = FAISS.from_documents(
            documents=processed_docs,
            embedding=self.embeddings
        )

        # 保存数据库
        faiss_index.save_local(db_path)
        return faiss_index

    def load_vector_db(self, db_path: str = "faiss_bge_db") -> FAISS:
        """加载向量数据库"""
        return FAISS.load_local(
            folder_path=db_path,
            embeddings=self.embeddings,
            allow_dangerous_deserialization=True
        )



builder = VectorDBBuilder(model_path="rag_app/bge-large-zh-v1.5",use_gpu=False)

# 创建数据库
# db = builder.create_vector_db("resource", "custom_db_path")

# 加载数据库
# 7. 相似度搜索示例
# loaded_db = builder.load_vector_db("custom_db_path")
# query = "如何评估公司价值？"
# results = loaded_db.similarity_search(query, k=2)  # 返回最相关的2个结果
# for res in results:
#     print(f"内容: {res.page_content}\n来源: {res.metadata['source']}\n{'='*50}")

# # 修改后的相似度搜索示例
# loaded_db = builder.load_vector_db("custom_db_path")
# query = "如何评估公司价值？"
#
# # 方法1：使用 similarity_search_with_score 获取分数
# results_with_scores = loaded_db.similarity_search_with_score(query, k=2)
# for doc, score in results_with_scores:
#     print(f"相似度分数: {score} (分数越小表示越相似)")
#     print(f"内容: {doc.page_content}\n来源: {doc.metadata['source']}\n{'='*50}")
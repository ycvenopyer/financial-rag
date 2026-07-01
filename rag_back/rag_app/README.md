知识库检索方法示例如下：
    # 从向量数据库中检索相关文本
    relevant_docs = db.similarity_search(prompt, k=2)
    relevant_text = " ".join([doc.page_content for doc in relevant_docs])
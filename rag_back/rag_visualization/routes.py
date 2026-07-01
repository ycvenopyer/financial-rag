from flask import Blueprint, jsonify, request
from rag_app.create_vector_db import builder
import os
from werkzeug.utils import secure_filename
from langchain_community.document_loaders import (
    TextLoader,
    PDFMinerLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

ragvisbp = Blueprint('rag_visualization', __name__)

def get_total_index_count(vector_db):
    """获取向量数据库中的总文档/索引数量"""
    return vector_db.index.ntotal

def get_document_by_index(vector_db, index):
    """通过位置索引获取文档"""
    if index >= vector_db.index.ntotal:
        raise IndexError(f"索引超出范围，最大索引为 {vector_db.index.ntotal - 1}")

    # 获取实际的文档存储ID
    docstore_id = vector_db.index_to_docstore_id[index]
    return vector_db.docstore.search(docstore_id)

@ragvisbp.route('/rag/visualization/total_index_count', methods=['POST'])
def get_total_index():
    try:
        data = request.get_json()
        db_name = data.get('db_name')
        if db_name is None:
            return jsonify({'error': 'No index provided'}), 400
        vector_db = builder.load_vector_db(db_name)
        total_index = get_total_index_count(vector_db)
        return jsonify({'total_index_count': total_index})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ragvisbp.route('/rag/visualization/document_by_index', methods=['POST'])
def get_document():
    try:
        data = request.get_json()
        index = data.get('index')
        db_name = data.get('db_name')
        if index is None:
            return jsonify({'error': 'No index provided'}), 400
        vector_db = builder.load_vector_db(db_name)
        document = get_document_by_index(vector_db, index)
        result = {
            'page_content': document.page_content,
            'metadata': document.metadata
        }
        return jsonify(result)
    except IndexError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ragvisbp.route('/rag/visualization/add_file_to_db', methods=['POST'])
def add_file_to_db():
    try:
        # 检查请求中是否包含文件
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        file = request.files['file']
        # 检查文件名是否为空
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        # 确保文件名安全
        filename = secure_filename(file.filename)
        # 保存文件到临时目录
        temp_folder = 'temp_files'
        if not os.path.exists(temp_folder):
            os.makedirs(temp_folder)
        file_path = os.path.join(temp_folder, filename)
        file.save(file_path)

        db_name = request.form.get('db_name')
        if db_name is None:
            return jsonify({'error': 'No index provided'}), 400

        # 加载现有的向量数据库
        vector_db = builder.load_vector_db(db_name)

        # 加载新文件
        if filename.lower().endswith(".pdf"):
            loader = PDFMinerLoader(file_path)
            docs = loader.load()
        elif filename.lower().endswith(".html") or filename.lower().endswith(".htm"):
            loader = UnstructuredHTMLLoader(file_path)
            docs = loader.load()
        elif filename.lower().endswith(".md"):
            loader = UnstructuredMarkdownLoader(file_path)
            docs = loader.load()
        elif filename.lower().endswith(".txt"):
            loader = TextLoader(file_path, encoding='utf-8')
            docs = loader.load()
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        


        # 第一阶段：按标题分割
        docs = builder._split_by_headings(docs)

        # 第二阶段：按特殊字符分割
        docs = builder._split_by_special_chars(docs)

        # 第三阶段：按token数量分割
        docs = builder._split_by_tokens(docs)

        # 添加/增强元数据
        for doc in docs:
            doc.metadata.update({
                "source": doc.metadata.get("source", "unknown"),
                "content_length": len(doc.page_content),
                "content_hash": hash(doc.page_content)
            })

        # 将新文档添加到向量数据库
        vector_db.add_documents(docs)

        # 保存更新后的向量数据库到本地
        vector_db.save_local(db_name)

        # 删除临时文件
        os.remove(file_path)

        return jsonify({'message': 'File added to the database successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
import os

# 确保上传文件夹存在
UPLOAD_FOLDER = '.\\rag_eval\\RAG_evalFile'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
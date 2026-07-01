# 金融知识 RAG 后端

Flask 后端服务，为金融知识 RAG 系统提供 API，涵盖智能问答、知识库管理、RAG 评估和 Prompt 评估四大模块。

完整项目说明见仓库根目录 [README.md](../README.md)。

---

## 技术栈

| 类别 | 技术 |
|------|------|
| Web 框架 | Flask 3 + Flask-CORS |
| ORM | SQLAlchemy 2 + Flask-SQLAlchemy |
| LLM | 智谱 AI（glm-4-flash / glm-4-plus） |
| 嵌入模型 | BAAI/bge-large-zh-v1.5（本地 CPU 推理） |
| 向量库 | FAISS |
| RAG 框架 | LangChain + LangChain-Community |
| 评估 | Ragas 0.2 |
| 重排序 | BAAI/bge-reranker-large |
| 文档解析 | pdfplumber / PyMuPDF / BeautifulSoup4 |

---

## 环境要求

- Python 3.11+
- 至少 4GB 可用内存（本地运行 BGE 嵌入模型）
- 约 3GB 磁盘空间（含嵌入模型与 FAISS 向量库，首次运行需自行准备）

---

## 快速开始

### 1. 安装依赖

```bash
cd rag_back

# 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置 API Key

通过环境变量 `ZHIPU_API_KEY` 传入智谱 AI 密钥（读取逻辑见 `rag_app/apikey.py`）：

**Windows (PowerShell):**
```powershell
$env:ZHIPU_API_KEY="你的智谱APIKey"
```

**Linux / macOS:**
```bash
export ZHIPU_API_KEY="你的智谱APIKey"
```

### 3. 准备模型与向量库

以下目录体积较大，默认被根目录 `.gitignore` 忽略，克隆仓库后需自行准备：

| 路径 | 说明 |
|------|------|
| `rag_app/bge-large-zh-v1.5/` | 本地嵌入模型 |
| `faiss_bge_db_finance_book/` | 金融书籍向量库 |
| `faiss_bge_db_eastmoney_report/` | 研报向量库 |
| `faiss_bge_db_webnews/` | 财经新闻向量库 |

若向量库缺失，可参考下方「知识库构建」从 `resource/` 原始数据重新生成。

### 4. 启动服务

```bash
python app.py
```

默认监听 `http://127.0.0.1:5000`，首次启动会自动在 `instance/` 下创建 SQLite 数据库文件。

---

## 项目结构

```
rag_back/
├── app.py                        # Flask 入口，注册蓝图与数据库
├── database.py                   # SQLAlchemy 实例
├── requirements.txt              # Python 依赖
├── rag_app/                      # RAG 问答核心
│   ├── config.py                 # 报告输出目录等配置
│   ├── apikey.py                 # 智谱 API Key（环境变量）
│   ├── models.py                 # 对话数据模型
│   ├── ragfunc.py                # 检索、生成、查询改写、重排序
│   ├── report.py                 # Markdown → HTML → PDF
│   ├── routes.py                 # RAG 对话 API
│   ├── create_vector_db.py       # 向量库构建器
│   └── bge-large-zh-v1.5/       # 本地嵌入模型（需自行下载）
├── rag_eval/                     # RAG 评估（Ragas）
│   ├── config.py                 # 评估文件上传目录
│   ├── models.py                 # 评估任务与轮次模型
│   ├── rageval.py                # 评估逻辑与文件解析
│   ├── routes.py                 # 评估 API
│   └── RAG_evalFile/             # 上传的 CSV / Excel（运行时生成）
├── prompt_eval/                  # Prompt 评估与优化
│   ├── models.py
│   ├── prompteval.py             # Ragas 指标评估
│   └── routes.py                 # Prompt CRUD、评估、优化 API
├── rag_visualization/            # 知识库可视化管理
│   └── routes.py                 # 文档浏览与文件上传
├── resource/                     # 原始知识数据与采集脚本
│   ├── finance_books/            # 金融书籍 txt
│   ├── eastmoney-report/         # 东方财富研报
│   ├── webnews/                  # 财经新闻
│   ├── wiki/                     # 商业/金融维基词条
│   ├── stock/                    # A 股日线 CSV
│   ├── convert_documents.py      # PDF → TXT
│   ├── get_stock_data.py         # 股票数据采集
│   └── clean_texts.py            # 文本清洗
├── faiss_bge_db_*/               # FAISS 向量库（需自行构建或拷贝）
├── instance/                     # SQLite 数据库（运行时生成）
│   ├── rag.db                    # 对话数据
│   ├── ragaseval.db              # RAG 评估数据
│   └── prompt.db                 # Prompt 评估数据
└── report/                       # 生成的 PDF 报告（运行时生成）
```

---

## 模块说明

### rag_app — RAG 智能问答

- 三个 FAISS 知识库联合检索，加权合并后返回 Top-K 结果
- 基于对话历史的查询改写，提升多轮对话检索效果
- BGE-Reranker 对检索结果二次排序
- 支持 Markdown 研究报告生成并导出 PDF

### rag_eval — RAG 评估

- 基于 Ragas 评估上下文召回率、忠实度、事实正确性
- 支持上传 CSV / Excel 格式评估数据集
- 多轮评估结果持久化到 `ragaseval.db`

### prompt_eval — Prompt 评估与优化

- 支持 10+ 种 Ragas 指标或自定义指标
- 自动填充 Prompt 模板变量、调用大模型生成响应
- 评估后可自动优化 Prompt，支持多轮迭代

### rag_visualization — 知识库管理

- 分页浏览向量库文档块
- 支持 txt / pdf / html / md 格式上传到指定知识库

---

## API 概览

### RAG 对话（`/rag`）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/rag` | 获取所有对话 |
| POST | `/rag/talks` | 创建新对话 |
| POST | `/rag/talks/{id}` | 发送消息，返回答案与检索来源 |
| POST | `/rag/talks/{id}/report` | 生成研究报告 PDF |
| GET | `/rag/talks/{id}` | 获取对话历史 |
| PUT | `/rag/talks/{id}` | 修改对话名称 |
| DELETE | `/rag/talks/{id}` | 删除对话 |
| GET | `/download/{filename}` | 下载 PDF 报告 |

### RAG 评估（`/ragas`）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/ragas` | 获取所有任务 |
| POST | `/ragas/tasks` | 创建评估任务 |
| POST | `/ragas/tasks/{id}/evals` | 上传评估文件，创建评估轮次 |
| GET | `/ragas/tasks/{id}/evals/{tid}/` | 执行 Ragas 评估 |
| GET | `/ragas/tasks/{id}/results` | 获取所有轮次结果 |

### Prompt 评估（`/prompt`）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/prompt` | 获取所有任务 |
| POST | `/prompt/tasks` | 创建任务 |
| POST | `/prompt/tasks/{id}/fill-template` | 自动填充模板变量 |
| POST | `/prompt/tasks/{id}/generate-response/{tid}` | 获取大模型响应 |
| POST | `/prompt/tasks/{id}/evals/{tid}/optimize` | 评估并优化 Prompt |

### 知识库管理（`/rag/visualization`）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/rag/visualization/total_index_count` | 获取向量库文档总数 |
| POST | `/rag/visualization/document_by_index` | 按索引获取文档内容 |
| POST | `/rag/visualization/add_file_to_db` | 上传文件到知识库 |

---

## 知识库构建（可选）

项目可预置已构建的 FAISS 向量库。如需从原始数据重新构建：

```python
from rag_app.create_vector_db import VectorDBBuilder

builder = VectorDBBuilder(
    model_path="rag_app/bge-large-zh-v1.5",
    use_gpu=False
)

db = builder.create_vector_db(
    folder_path="resource/finance_books",
    db_path="faiss_bge_db_finance_book"
)
```

文档处理流程：按标题分割 → 按特殊字符分割 → 按 token 数（500 tokens，100 overlap）分割。

---

## 数据库说明

Flask-SQLAlchemy 通过 `SQLALCHEMY_BINDS` 将三类数据分离到独立 SQLite 文件：

| 绑定键 | 文件 | 用途 |
|--------|------|------|
| 默认 | `instance/rag.db` | RAG 对话记录 |
| `ragas` | `instance/ragaseval.db` | RAG 评估任务与结果 |
| `prompt` | `instance/prompt.db` | Prompt 评估任务与结果 |

---

## 注意事项

- 首次启动会加载 BGE 嵌入模型，可能需要数十秒，属正常现象
- `bge-reranker-large` 在首次使用时由 Hugging Face 自动下载到本地缓存
- 生产环境请将 `app.run(debug=True)` 替换为 WSGI 服务器（如 gunicorn、waitress）
- 本项目仅用于学术研究与学习目的

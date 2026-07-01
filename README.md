# 金融知识 RAG 系统

一个面向金融领域的检索增强生成（RAG）系统，集成知识库问答、知识库可视化管理、RAG 质量评估和 Prompt 评估优化四大功能模块。前端基于 Vue 3 + Element Plus，后端基于 Flask + LangChain，以 BGE 中文嵌入模型和智谱 AI 大模型为核心驱动。

---

## 功能概览

### RAG 应用 -- 智能金融问答
- 多轮对话式金融知识问答，支持对话历史上下文理解
- 多知识库联合检索（金融书籍、研报、财经新闻），加权排序后取最相关结果
- 查询改写：基于对话历史将用户问题改写为独立的检索查询语句
- 支持 Markdown 格式的研究报告自动生成，并可下载为 PDF
- 每条回答展示参考来源，支持折叠展开查看检索到的原文

### 知识库管理
- 支持 txt / pdf / html / md 四种格式文档上传到知识库
- 分页浏览知识库中每个文档块的内容和元信息
- 三个独立知识库：金融书籍、东方财富研报、财经新闻

### RAG 评估平台
- 基于 [Ragas](https://docs.ragas.io/) 框架，评估上下文召回率、忠实度、事实正确性三项指标
- 支持上传 CSV / Excel 格式的评估数据集
- ECharts 趋势图展示多轮评估的指标变化
- 可视化仪表盘展示每轮评估的详细得分

### Prompt 评估与优化平台
- 支持 10+ 种 Ragas 评估指标或自定义指标进行 Prompt 质量评估
- 自动填充 Prompt 模板变量（由大模型替换占位符为真实实体）
- 一键调用大模型获取响应，评估并自动优化 Prompt
- 多轮迭代评估，ECharts 折线图追踪指标走势

---

## 技术栈

| 层级 | 技术 |
|------|------|
| **前端框架** | Vue 3 (Composition API) + Vite 6 |
| **UI 组件库** | Element Plus |
| **状态管理 / 路由** | Pinia / Vue Router 4 |
| **图表** | ECharts 5 |
| **HTTP 客户端** | Axios |
| **后端框架** | Flask 3 + Flask-CORS |
| **ORM** | SQLAlchemy 2 + Flask-SQLAlchemy (SQLite) |
| **LLM** | 智谱 AI ChatGLM (glm-4-flash / glm-4-plus) |
| **嵌入模型** | BAAI/bge-large-zh-v1.5 (本地部署，Sentence-Transformers) |
| **向量数据库** | FAISS (CPU) |
| **RAG 框架** | LangChain + LangChain-Community |
| **评估框架** | Ragas 0.2 |
| **重排序** | BAAI/bge-reranker-large (CrossEncoder) |
| **文档解析** | pdfplumber / PyMuPDF / BeautifulSoup4 / python-markdown2 |
| **金融数据** | akshare |

---

## 项目结构

```
rag/
├── rag_back/                         # 后端
│   ├── app.py                        # Flask 入口，注册蓝图和数据库
│   ├── database.py                   # SQLAlchemy 实例
│   ├── requirements.txt              # Python 依赖
│   ├── rag_app/                      # RAG 应用核心
│   │   ├── config.py                 # 配置
│   │   ├── create_vector_db.py       # 向量库构建器（多阶段文档分割）
│   │   ├── models.py                 # 对话数据模型
│   │   ├── ragfunc.py                # RAG 检索器 + 生成器（查询改写/重排序/报告生成）
│   │   ├── report.py                 # Markdown → HTML → PDF 转换
│   │   ├── routes.py                 # RAG 对话 API
│   │   └── bge-large-zh-v1.5/       # 本地嵌入模型
│   ├── rag_eval/                     # RAG 评估
│   │   ├── config.py                 # 上传文件目录配置
│   │   ├── models.py                 # 评估任务和轮次模型
│   │   ├── rageval.py                # Ragas 评估逻辑 + 文件解析
│   │   ├── routes.py                 # 评估 API
│   │   └── RAG_evalFile/             # 上传的评估文件
│   ├── prompt_eval/                  # Prompt 评估与优化
│   │   ├── models.py                 # Prompt 评估数据模型
│   │   ├── prompteval.py             # Ragas 评估逻辑
│   │   └── routes.py                 # Prompt CRUD + 评估 + 优化 + 模板填充 API
│   ├── rag_visualization/            # 知识库可视化
│   │   └── routes.py                 # 向量库文档浏览 + 文件上传 API
│   ├── resource/                     # 原始知识数据
│   │   ├── finance_books/            # 金融经典书籍 txt
│   │   ├── eastmoney-report/         # 东方财富研报 txt
│   │   ├── webnews/                  # 财经新闻 txt
│   │   ├── wiki/                     # 商业/金融维基百科词条
│   │   ├── stock/                    # A 股日线 CSV
│   │   ├── eastmoney_news/           # 东方财富新闻原始数据
│   │   ├── convert_documents.py      # PDF → TXT 转换脚本
│   │   ├── get_stock_data.py         # 股票数据采集脚本
│   │   └── clean_texts.py            # 文本清洗脚本
│   ├── faiss_bge_db_finance_book/    # 金融书籍向量库
│   ├── faiss_bge_db_eastmoney_report/# 研报向量库
│   ├── faiss_bge_db_webnews/         # 新闻向量库
│   └── instance/                     # SQLite 数据库文件
│       ├── rag.db                    # 对话数据
│       ├── ragaseval.db              # RAG 评估数据
│       └── prompt.db                 # Prompt 评估数据
├── rag_front/                        # 前端
│   ├── package.json                  # Node.js 依赖
│   ├── vite.config.js                # Vite 配置（含自动导入/组件解析）
│   ├── index.html                    # 入口 HTML
│   └── src/
│       ├── main.js                   # Vue 应用入口
│       ├── App.vue                   # 根组件
│       ├── router/index.js           # 路由配置
│       ├── views/
│       │   ├── MainPage.vue          # 主页面（Tab 导航）
│       │   ├── RAG.vue               # RAG 对话界面
│       │   ├── KnowledgeBase.vue     # 知识库管理界面
│       │   ├── RAG_eval.vue          # RAG 评估任务列表
│       │   └── Prompt_eval.vue       # Prompt 评估任务列表
│       └── components/
│           ├── TaskList.vue          # 评估任务列表通用组件
│           ├── TaskCard.vue          # 评估任务卡片
│           ├── RAGevalDetail.vue     # RAG 评估详情（仪表盘+趋势图）
│           └── PromptevalDetail.vue  # Prompt 评估与优化详情
└── docs/                             # 项目迭代文档
    ├── 迭代一/                       # 第一轮迭代：调研与分析
    ├── 迭代二/                       # 第二轮迭代：需求设计
    ├── 迭代三/                       # 第三轮迭代：优化与交付
    └── 测试基准集/FinanceIQ/         # 金融问答基准测试集
```

---

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- 至少 4GB 可用内存（本地运行 BGE 嵌入模型）
- 约 3GB 磁盘空间（含嵌入模型和向量库）

### 1. 克隆项目

```bash
git clone <repo-url>
cd rag
```

### 2. 后端安装与运行

```bash
cd rag_back

# 创建虚拟环境（推荐）
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务（默认 http://127.0.0.1:5000）
python app.py
```

### 3. 前端安装与运行

```bash
cd rag_front

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端默认运行在 `http://localhost:5173`，通过 Axios 请求后端 `http://127.0.0.1:5000`。

### 4. 配置 API Key

本项目通过环境变量 `ZHIPU_API_KEY` 统一管理智谱 AI API Key，无需修改源码。

**Windows (PowerShell):**
```powershell
$env:ZHIPU_API_KEY="你的智谱APIKey"
python app.py
```

**Linux / macOS:**
```bash
export ZHIPU_API_KEY="你的智谱APIKey"
python app.py
```

也可将 export 语句写入 `~/.bashrc` 或 `~/.zshrc` 持久化。

---

## 知识库构建（可选）

项目已预置构建好的 FAISS 向量库。如需重新构建：

```python
from rag_app.create_vector_db import VectorDBBuilder

builder = VectorDBBuilder(
    model_path="rag_app/bge-large-zh-v1.5",
    use_gpu=False
)

# 构建金融书籍向量库
db = builder.create_vector_db(
    folder_path="resource/finance_books",
    db_path="faiss_bge_db_finance_book"
)
```

文档处理流程：按标题分割 → 按特殊字符分割 → 按 token 数（500 tokens, 100 overlap）分割。

---

## API 概览

### RAG 对话
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/rag` | 获取所有对话列表 |
| POST | `/rag/talks` | 创建新对话 |
| POST | `/rag/talks/{id}` | 发送消息，返回 AI 回答 + 检索来源 |
| POST | `/rag/talks/{id}/report` | 生成研究报告 PDF |
| GET | `/rag/talks/{id}` | 获取对话历史 |
| GET | `/download/{filename}` | 下载生成的 PDF 报告 |

### RAG 评估
| 方法 | 路径 | 说明 |
|------|------|------|
| GET/POST | `/ragas/tasks` | 任务列表 / 创建任务 |
| POST | `/ragas/tasks/{id}/evals` | 上传评估文件，创建评估轮次 |
| GET | `/ragas/tasks/{id}/evals/{tid}/` | 执行 Ragas 评估 |
| GET | `/ragas/tasks/{id}/results` | 获取所有轮次结果 |

### Prompt 评估与优化
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/prompt/tasks/{id}/fill-template` | 自动填充模板变量 |
| POST | `/prompt/tasks/{id}/generate-response/{tid}` | 获取大模型响应 |
| POST | `/prompt/tasks/{id}/evals/{tid}/optimize` | 评估并优化 Prompt |

### 知识库管理
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/rag/visualization/total_index_count` | 获取向量库文档总数 |
| POST | `/rag/visualization/document_by_index` | 按索引获取文档内容 |
| POST | `/rag/visualization/add_file_to_db` | 上传文件到知识库 |

---

## 核心技术实现

**多知识库联合检索**：三个 FAISS 向量库独立检索后，按加权分数合并排序，返回 Top-K 结果。

**查询改写**：基于对话历史，由 LLM 将用户的指代性问句改写为完整的独立查询语句，再送入向量库检索。

**重排序**：使用 BGE-Reranker (CrossEncoder) 对检索结果进行二次排序，提升召回精度。

**报告生成**：LLM 生成 Markdown 格式报告 → markdown2 转 HTML → PyMuPDF (fitz) 将 HTML 渲染为 PDF。

**Prompt 自动优化**：将当前 Prompt、参考答案和评估结果发送给 LLM（glm-4-plus），由 LLM 生成优化后的 Prompt，支持多轮迭代。

**嵌入模型**：BGE-large-zh-v1.5 在 CPU 上运行，向量归一化后存入 FAISS。

**多数据库绑定**：Flask-SQLAlchemy 使用 `SQLALCHEMY_BINDS` 将对话、RAG 评估、Prompt 评估三部分数据分离到三个独立的 SQLite 数据库。

---

## 数据来源

| 数据类别 | 来源 | 数量 |
|----------|------|------|
| 金融书籍 | 经典投资/金融教材 | 9 本 |
| 东方财富研报 | 行业研究报告 | 数千篇 |
| 财经新闻 | CnOpenData / 东方财富新闻 | 数十篇 |
| 维基百科词条 | 商业/金融相关术语 | ~100 词条 |
| 股票日线 | akshare A 股数据 | ~20 只 |

---

## 许可证

本项目仅用于学术研究与学习目的。

# 金融知识 RAG 前端

Vue 3 单页应用，为金融知识 RAG 系统提供 Web 界面，包含智能问答、知识库管理、RAG 评估和 Prompt 评估四大功能模块。

完整项目说明见仓库根目录 [README.md](../README.md)。后端 API 文档见 [rag_back/README.md](../rag_back/README.md)。

---

## 技术栈

| 类别 | 技术 |
|------|------|
| 框架 | Vue 3（Composition API） |
| 构建工具 | Vite 6 |
| UI 组件库 | Element Plus |
| 状态管理 | Pinia |
| 路由 | Vue Router 4 |
| 图表 | ECharts 5 |
| HTTP 客户端 | Axios |
| 自动导入 | unplugin-auto-import / unplugin-vue-components |

---

## 环境要求

- Node.js 18+
- 后端服务已启动（默认 `http://127.0.0.1:5000`）

---

## 快速开始

### 1. 安装依赖

```bash
cd rag_front
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

默认访问地址：`http://localhost:5173`

### 3. 构建生产版本

```bash
npm run build
```

构建产物输出到 `dist/` 目录，可通过任意静态文件服务器部署：

```bash
npm run preview
```

---

## 后端连接配置

API 基础地址定义在 `src/config.js`：

```javascript
export const API_BASE = 'http://127.0.0.1:5000';
```

若后端运行在其他地址或端口，修改此文件即可。Axios 实例在 `main.js` 中注册为全局属性 `$http`，各组件通过 `API_BASE` 拼接请求路径。

**注意：** 后端需开启 CORS（`rag_back/app.py` 中已配置 Flask-CORS），否则浏览器会拦截跨域请求。

---

## 项目结构

```
rag_front/
├── index.html                    # 入口 HTML
├── package.json                  # 依赖与脚本
├── vite.config.js                # Vite 配置（路径别名、Element Plus 自动导入）
├── src/
│   ├── main.js                   # 应用入口，注册 Vue / Pinia / Router / Element Plus
│   ├── App.vue                   # 根组件
│   ├── config.js                 # API 基础地址
│   ├── router/
│   │   └── index.js              # 路由配置
│   ├── views/
│   │   ├── MainPage.vue          # 主页面（Tab 导航容器）
│   │   ├── RAG.vue               # RAG 多轮对话界面
│   │   ├── KnowledgeBase.vue     # 知识库浏览与上传
│   │   ├── RAG_eval.vue          # RAG 评估任务列表
│   │   └── Prompt_eval.vue       # Prompt 评估任务列表
│   └── components/
│       ├── TaskList.vue          # 评估任务列表（RAG / Prompt 共用）
│       ├── TaskCard.vue          # 评估任务卡片
│       ├── RAGevalDetail.vue     # RAG 评估详情（仪表盘 + ECharts 趋势图）
│       └── PromptevalDetail.vue  # Prompt 评估与优化详情
└── public/                       # 静态资源
```

---

## 功能模块

### RAG 应用（`RAG.vue`）

- 多轮对话式金融知识问答
- 侧边栏管理对话列表（新建、重命名、删除）
- 展示 AI 回答及检索来源，支持折叠查看原文
- 支持生成 Markdown 研究报告并下载 PDF

### 知识库管理（`KnowledgeBase.vue`）

- 切换三个知识库：金融书籍、东方财富研报、财经新闻
- 分页浏览向量库中的文档块
- 上传 txt / pdf / html / md 文件到指定知识库

### RAG 评估平台（`RAG_eval.vue` + `RAGevalDetail.vue`）

- 创建与管理 RAG 评估任务
- 上传 CSV / Excel 评估数据集
- ECharts 趋势图展示多轮评估指标变化
- 仪表盘展示上下文召回率、忠实度、事实正确性等得分

### Prompt 评估平台（`Prompt_eval.vue` + `PromptevalDetail.vue`）

- 创建与管理 Prompt 评估任务
- 编辑 Prompt 模板，自动填充变量
- 一键调用大模型获取响应并评估
- 支持多轮迭代优化，折线图追踪指标走势

---

## 路由

| 路径 | 组件 | 说明 |
|------|------|------|
| `/` | `MainPage` | 主页，Tab 切换四个功能模块 |
| `/rag-eval/:id` | `RAGevalDetail` | RAG 评估任务详情 |
| `/prompt-eval/:id` | `PromptevalDetail` | Prompt 评估任务详情 |

评估任务列表页内点击卡片跳转至对应详情路由。

---

## 开发说明

### 路径别名

`vite.config.js` 中配置了 `@` → `src/`，引用示例：

```javascript
import TaskCard from '@/components/TaskCard.vue'
import { API_BASE } from '@/config'
```

### Element Plus 自动导入

通过 `unplugin-auto-import` 和 `unplugin-vue-components`，Element Plus 组件与 API 无需手动 import，直接在模板中使用即可。

### 联调流程

1. 终端一：在 `rag_back/` 启动 Flask 后端
   ```bash
   python app.py
   ```
2. 终端二：在 `rag_front/` 启动 Vite 开发服务器
   ```bash
   npm run dev
   ```
3. 浏览器访问 `http://localhost:5173`

---

## 注意事项

- `node_modules/` 和 `dist/` 已被根目录 `.gitignore` 忽略，克隆后需执行 `npm install`
- 开发模式下 Vite 默认端口为 5173，与后端 5000 端口不同，依赖 CORS 跨域通信
- 本项目仅用于学术研究与学习目的

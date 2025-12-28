利用 `hello-agents` 库构建一个支持多文档管理的科研助手（Paper Agent）。

产品需求文档（PRD）拆解为 **核心功能**、**Agent 设计（基于 hello-agents）**、**数据架构** 和 **交互流程** 四个部分。

---

### 1. 产品愿景 (Product Vision)

打造一个**个人专属的科研知识库 Agent**。用户可以上传 PDF 论文，Agent 会自动阅读并存储。用户不仅可以针对单篇论文提问，还可以跨多篇论文进行知识关联和总结。

---

### 2. 核心功能需求 (Functional Requirements)

我们将需求分为 **P0 (MVP 核心)** 和 **P1 (进阶功能)**。

#### P0: 核心功能 (必须有)

1. **论文入库 (Paper Ingestion):**
* 支持上传 PDF 文件。
* 自动提取论文元数据（标题、文件名）。
* 文本分块（Chunking）并向量化（Embedding）。
* **关键点：** 必须给每个 Chunk 打上 `paper_id` 或 `title` 的标签，以便后续区分是哪篇论文的内容。


2. **多论文管理 (Library Management):**
* 查看当前已保存的论文列表。
* 删除指定论文（同时清理对应的向量数据）。


3. **单篇深度对话:**
* 指定某篇论文进行提问（例如：“帮我总结 Attention is all you need 这篇的创新点”）。


4. **跨论文问答 (Multi-Paper Chat):**
* 不指定论文，向整个知识库提问（例如：“这几篇论文关于 Transformer 架构的优化有什么共同点？”）。



#### P1: 进阶功能 (后续迭代)

1. **引用溯源:** 回答时在文末标注参考了哪篇论文的哪一段。
2. **自动摘要:** 上传成功后，主动生成一段 200 字的摘要。
3. **元数据修正:** 用户手动修改识别错误的标题。

---

### 3. Agent 架构设计 (基于 hello-agents)

在 `hello-agents` 框架下，我们需要设计 Agent 的**角色**、**工具 (Tools)** 和 **工作流 (Workflow)**。

#### A. 角色定义

* **Name:** `ResearchAssistant`
* **Persona:** 你是一位资深的科研助理，擅长阅读学术论文，能够准确提取信息、总结观点，并能综合多篇文献进行对比分析。

#### B. 工具集 (Tools Design)

Agent 不直接操作数据库，而是通过工具与环境交互。你需要实现以下 Python 函数并注册为工具：

1. **`tool_upload_paper(file_path)`**:
* 功能：读取 PDF -> 提取文本 -> 切分 -> 调用 Embedding 模型 -> 存入向量库（附带 metadata）。
* 返回：Success 消息 + 论文 ID。


2. **`tool_list_papers()`**:
* 功能：查询数据库中所有去重后的论文标题/ID。
* 返回：论文列表字符串。


3. **`tool_query_specific_paper(query, paper_name)`**:
* 功能：RAG 检索。在向量库中进行过滤（Filter），仅检索 `metadata.title == paper_name` 的内容，然后生成回答。
* 返回：基于该论文的回答。


4. **`tool_query_knowledge_base(query)`**:
* 功能：全局 RAG 检索。不加过滤条件，检索库中相似度最高的 Top-K 片段。
* 返回：综合回答。



#### C. 编排逻辑 (Orchestration)

利用 `hello-agents` 的决策机制，让 Agent 自动判断意图：

* **场景 1：** 用户说“帮我上传 `test.pdf`” -> Agent 调用 `tool_upload_paper`。
* **场景 2：** 用户说“列出我所有的论文” -> Agent 调用 `tool_list_papers`。
* **场景 3：** 用户说“`DeepSeek` 这篇论文讲了什么？” -> Agent 识别出具体的论文实体，调用 `tool_query_specific_paper`。
* **场景 4：** 用户说“最近大模型在推理优化上有什么趋势？” -> 这是一个概括性问题，Agent 调用 `tool_query_knowledge_base`。

---

### 4. 数据层设计 (Data Architecture)

这是实现“多 Paper 保存”的关键。

使用 hello-agents 的 NoteTool 工具保存多 paper 于本地



---

### 5. 用户交互流程 (User Flow)

假设你使用 Gradio 或命令行作为前端：

1. **初始化:** 启动程序，加载本地现有的向量数据库索引。
2. **上传阶段:**
* 用户输入：`/upload path/to/paper.pdf`
* 系统反馈：`✅ 论文《Paper Title》解析完成，已存入知识库。`


3. **查询阶段:**
* 用户输入：`这篇论文对比了哪些模型？` (Agent 根据上下文推断是针对刚上传的论文)
* 用户输入：`帮我对比一下 Paper A 和 Paper B 的实验数据。`
* Agent 思考：需要分别检索 Paper A 和 Paper B 的信息。
* Agent 回答：`根据 Paper A，数据是...；根据 Paper B，数据是...；二者对比如下...`

---

### 6. 快速上手 (Getting Started)

1. 安装依赖：`pip install -e .`
2. 上传论文：`python main.py ingest path/to/paper.pdf`
3. 查看列表：`python main.py list`
4. 针对单篇提问：`python main.py ask "attention 机制的贡献" --paper "Attention Is All You Need"`
5. 跨论文问答：`python main.py ask "Transformer 模型的共性"`
6. 启动 Agent：`python main.py agent`

---

### 7. 代码实现框架 (Code Architecture)

#### 7.1 目录总览

```
PaperTalk/
├── main.py                # CLI 入口，委托给 PaperTalkCLI
├── papertalk/
│   ├── __init__.py        # 包导出入口
│   ├── agent.py           # ResearchAssistant 构建器
│   ├── cli.py             # 命令行交互层
│   ├── config.py          # 路径/参数配置
│   ├── models.py          # PaperRecord 数据结构
│   ├── pdf_utils.py       # PDF 元数据提取、拷贝与 slug 生成
│   ├── rag.py             # 基于 RAGTool 的检索管理器
│   ├── service.py         # 业务编排，串联 Library 与 RAG
│   ├── storage.py         # NoteTool + 本地索引封装
│   └── tools.py           # 4 个 PRD Tool 实现
└── data/                 # 运行期生成的 notes / papers / vector_store
```

#### 7.2 核心模块职责

| 模块 | 作用 | 关键逻辑 |
| --- | --- | --- |
| `papertalk.config` | 定义数据目录、命名空间、chunk 等默认参数 | 初始化 `data/` 目录，集中管理路径常量 |
| `papertalk.pdf_utils` | 处理 PDF 元信息 | 自动推断标题、复制文件至库、构建摘要表 |
| `papertalk.storage.PaperLibrary` | 对 NoteTool + JSON 索引的封装 | 负责注册/查询/删除 `PaperRecord`，并把摘要写入 NoteTool |
| `papertalk.rag.PaperRAGManager` | 对 `hello_agents.tools.RAGTool` 的轻量包装 | 统一 namespace，支持全局与单篇命名空间写入/搜索 |
| `papertalk.service.PaperService` | 业务中枢 | `ingest_paper` 串联 PDF 解析 → 库登记 → RAG 写入；`query_specific_paper` 与 `query_library` 调用 RAG Tool |
| `papertalk.tools` | PRD 提到的 4 个工具 | 分别调用 `PaperService` 完成上传、列表、单篇/全局问答 |
| `papertalk.agent` | 构建 hello-agents `SimpleAgent` | 注册工具、配置 persona/system prompt，支持自动 Tool Calling |
| `papertalk.cli` | 面向 CLI 的用户体验 | `ingest / list / ask / agent` 四种子命令，便于脚本化集成 |

#### 7.3 数据流

1. **上传 (ingest)**: `main.py` → `PaperTalkCLI` → `PaperService.ingest_paper()` → `PaperLibrary` 生成 `paper_id` 并记笔记 → `PaperRAGManager` 使用 RAGTool 将 PDF 同时写入全局 namespace 与专属 namespace。
2. **单篇问答**: 工具或 CLI 调用 `PaperService.query_specific_paper()`，自动按 `paper_id` 过滤 RAG 命名空间，确保上下文纯净。
3. **跨论文问答**: 调用 `PaperService.query_library()`，命中全局 namespace，RAGTool 会返回包含引用的答案。
4. **列表/管理**: `PaperLibrary.as_rows()` 生成 Markdown 表格；删除时会同步清理 NoteTool 记录与 vector namespace。

#### 7.4 Agent 与工具编排

- `ResearchAssistant` (SimpleAgent) 的 system prompt 定义了角色、引用要求与错误处理策略。
- 工具注册顺序：上传 → 列表 → 单篇问答 → 全局问答，全部使用同一个 `PaperService` 实例确保状态一致。
- Agent 在对话中读取工具描述后，可根据用户意图自动发起 `[TOOL_CALL:...]`，完成 PRD 中的四种典型场景。






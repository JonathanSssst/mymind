# My Mind - Code Wiki

## 目录

1. [项目概述](#1-项目概述)
2. [整体架构](#2-整体架构)
3. [目录结构](#3-目录结构)
4. [核心模块说明](#4-核心模块说明)
5. [关键类与函数](#5-关键类与函数)
6. [数据模型与Schema](#6-数据模型与schema)
7. [依赖关系图](#7-依赖关系图)
8. [运行方式](#8-运行方式)
9. [API接口](#9-api接口)
10. [开发与调试](#10-开发与调试)

---

## 1. 项目概述

**My Mind** 是一个基于知识图谱的高中知识体系管理系统，旨在构建结构化的学科知识网络，展示知识点之间的前置依赖关系。项目包含 Web 可视化端和桌面编辑器两部分，支持 AI 辅助生成知识点内容和自动分析依赖关系。

### 核心功能

- **知识图谱可视化**：基于 Canvas 的力导向图，展示所有知识点及其依赖关系
- **多学科支持**：涵盖数学、物理、化学、生物、语文、英语、历史、地理、政治 9 大学科
- **知识点分类**：支持概念型、程序型、表征型、语言型、元认知型 5 种知识点类型
- **依赖关系管理**：硬依赖（必须先掌握）和软依赖（建议先掌握）两级强度
- **AI 辅助编辑**：基于火山引擎 DeepSeek 模型，自动完善知识点信息、分析依赖关系
- **课程标准对照**：支持人教版课程标准编号关联
- **数据验证**：完整的数据合法性校验体系

### 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | Flask 3.0+ |
| 前端模板 | Jinja2 |
| 前端可视化 | Canvas 2D / 原生 JavaScript |
| 桌面编辑器 | Tkinter |
| AI 服务 | 火山引擎 Ark (DeepSeek V4 Flash) |
| 数据存储 | JSON 文件 |
| 数据校验 | JSON Schema |

---

## 2. 整体架构

项目采用 **数据驱动的三层架构**：

```
┌─────────────────────────────────────────────────────┐
│                   表现层 (Presentation)              │
│  ┌──────────────┐         ┌──────────────────┐      │
│  │  Flask Web   │         │  Tkinter Editor  │      │
│  │  (app.py)    │         │   (editor.py)    │      │
│  └──────┬───────┘         └────────┬─────────┘      │
└─────────┼──────────────────────────┼────────────────┘
          │                          │
┌─────────▼──────────────────────────▼────────────────┐
│                   数据层 (Data)                      │
│  ┌─────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  topics │  │ dependencies │  │   clusters    │  │
│  │  .json  │  │   .json      │  │   .json       │  │
│  └─────────┘  └──────────────┘  └───────────────┘  │
│  ┌───────────────────────┐  ┌───────────────────┐  │
│  │ curriculum-standards  │  │    manifest.json  │  │
│  │      .json            │  │                   │  │
│  └───────────────────────┘  └───────────────────┘  │
└─────────────────────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────┐
│                   工具层 (Tools)                     │
│  ┌──────────────────┐     ┌─────────────────────┐  │
│  │  validate.py     │     │   JSON Schema       │  │
│  │  (数据校验)      │     │   (schema/*.json)   │  │
│  └──────────────────┘     └─────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### 架构特点

1. **文件即数据库**：所有数据以 JSON 文件形式存储在 `data/` 目录，无需数据库服务
2. **双端入口**：Web 端用于浏览和可视化，桌面端用于编辑和 AI 辅助生成
3. **共享数据层**：两端共享同一套 JSON 数据文件，通过文件系统同步
4. **Schema 先行**：数据结构由 JSON Schema 定义，配合验证脚本确保数据完整性

---

## 3. 目录结构

```
MyMind/
├── app.py                          # Flask Web 应用主入口
├── editor.py                       # Tkinter 桌面编辑器
├── requirements.txt                # Python 依赖清单
│
├── data/                           # 数据存储目录
│   ├── manifest.json               # 数据集元信息与文件清单
│   ├── topics.json                 # 知识点数据
│   ├── dependencies.json           # 知识点依赖关系
│   ├── clusters.json               # 知识聚类/分组
│   └── curriculum-standards.json   # 课程标准数据
│
├── schema/                         # JSON Schema 验证文件
│   ├── topics.schema.json
│   ├── dependencies.schema.json
│   ├── clusters.schema.json
│   └── curriculum-standards.schema.json
│
├── scripts/                        # 工具脚本
│   └── validate.py                 # 数据验证脚本
│
├── static/                         # 静态资源
│   ├── css/
│   │   └── style.css               # 全局样式
│   └── js/
│       └── graph.js                # 知识图谱 Canvas 可视化
│
└── templates/                      # Jinja2 模板
    ├── base.html                   # 基础布局模板
    ├── index.html                  # 首页（学科列表）
    ├── subject.html                # 学科详情页
    ├── topic.html                  # 知识点详情页
    └── graph.html                  # 知识图谱可视化页
```

---

## 4. 核心模块说明

### 4.1 Web 应用模块 ([app.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py))

**职责**：提供 HTTP 服务，渲染页面，提供 REST API。

**核心路由**：

| 路由 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 首页，展示所有学科及统计信息 |
| `/subject/<subject_name>` | GET | 学科详情页，按领域分组展示知识点 |
| `/topic/<topic_id>` | GET | 知识点详情页，含前置/后继依赖 |
| `/graph` | GET | 知识图谱可视化页面 |
| `/api/topics` | GET | 获取所有知识点 JSON |
| `/api/dependencies` | GET | 获取所有依赖关系 JSON |
| `/api/stats` | GET | 获取统计信息（主题数、依赖数、学科分布等） |

**关键工具函数**：

- `load_json(filename)`：从 `data/` 目录加载 JSON 文件，文件不存在时返回 `None`

### 4.2 桌面编辑器模块 ([editor.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py))

**职责**：提供图形化界面编辑知识点和依赖关系，支持 AI 辅助生成。

**主要功能**：

1. **知识点管理**（Topics 标签页）
   - 新增 / 删除 / 编辑知识点
   - 搜索过滤
   - 表单包含：ID、类型、科目、领域、名称、年龄、中心度、描述、学习目标、评估提示、课程标准

2. **依赖关系管理**（Dependencies 标签页）
   - 新增 / 删除依赖边
   - 设置依赖强度（hard/soft）和原因说明

3. **AI 辅助功能**
   - AI Complete：根据已有信息自动完善知识点字段
   - AI Analyze：自动分析知识点间的前置依赖关系

### 4.3 数据验证模块 ([scripts/validate.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py))

**职责**：校验数据文件的完整性和合法性。

**验证项**：

| 数据文件 | 验证内容 |
|----------|----------|
| topics.json | topicCount 一致性、ID 格式（8位数字）、ID 唯一性、描述非空、evidence 为数组、type 枚举值 |
| dependencies.json | edgeCount 一致性、topicId/prerequisiteId 存在性、无自依赖、strength 枚举值 |
| clusters.json | clusterCount 一致性、必填字段（subject/domain/age/summary） |
| curriculum-standards.json | curriculumCount 一致性、必填字段、标准编号格式 |
| manifest.json | 引用文件存在性、SHA256 哈希校验 |

### 4.4 前端可视化模块 ([static/js/graph.js](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js))

**职责**：在 Canvas 上渲染交互式知识图谱。

**核心功能**：

1. **力导向布局**：节点间斥力 + 边的弹簧力 + 中心吸引力
2. **交互操作**：拖拽节点、平移画布、缩放、悬停提示、点击选中
3. **学科过滤**：按学科筛选显示节点
4. **侧边详情面板**：展示选中节点的完整信息、前置/后继依赖链

**颜色编码**：

| 学科 | 颜色 |
|------|------|
| Mathematics | #2563eb (蓝) |
| Physics | #dc2626 (红) |
| Chemistry | #059669 (绿) |
| Biology | #16a34a (浅绿) |
| Chinese | #7c3aed (紫) |
| English | #d97706 (橙) |
| History | #9333ea (深紫) |
| Geography | #0891b2 (青) |
| Politics | #e11d48 (玫红) |

### 4.5 模板模块 ([templates/](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/))

| 模板 | 说明 |
|------|------|
| [base.html](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/base.html) | 基础布局，含导航栏、内容区、页脚，定义 title/content/scripts 三个块 |
| [index.html](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/index.html) | 首页，展示统计数据和学科卡片网格 |
| [subject.html](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/subject.html) | 学科页，按领域分组展示知识点卡片 |
| [topic.html](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/topic.html) | 知识点详情页，左侧内容 + 右侧依赖侧栏 |
| [graph.html](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/templates/graph.html) | 图谱页，左侧 Canvas + 右侧详情面板 |

---

## 5. 关键类与函数

### 5.1 TaxonomyEditor 类 ([editor.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L31-L614))

桌面编辑器主类，继承自 `tk.Tk`。

#### 成员变量

| 变量 | 类型 | 说明 |
|------|------|------|
| `topics_data` | dict | 知识点数据，结构同 topics.json |
| `deps_data` | dict | 依赖数据，结构同 dependencies.json |
| `current_topic_id` | str / None | 当前编辑的知识点 ID |

#### 核心方法

| 方法 | 行号 | 说明 |
|------|------|------|
| `__init__()` | [L32-L40](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L32-L40) | 初始化窗口、加载数据、构建 UI |
| `_build_ui()` | [L42-L52](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L42-L52) | 构建双标签页主界面 |
| `_build_topics_tab()` | [L54-L85](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L54-L85) | 构建知识点编辑标签页（左侧列表 + 右侧表单） |
| `_build_topic_form()` | [L87-L157](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L87-L157) | 构建知识点表单字段 |
| `_build_deps_tab()` | [L159-L175](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L159-L175) | 构建依赖关系标签页（表格视图） |
| `_refresh_topic_list()` | [L177-L184](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L177-L184) | 刷新左侧知识点列表，支持搜索过滤 |
| `_fill_form(t)` | [L197-L228](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L197-L228) | 将知识点数据填入表单 |
| `_collect_form()` | [L244-L266](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L244-L266) | 从表单收集数据，返回 dict |
| `_add_topic()` | [L268-L293](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L268-L293) | 新增知识点（生成随机 8 位 ID） |
| `_save_topic()` | [L295-L306](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L295-L306) | 保存当前编辑的知识点 |
| `_delete_topic()` | [L308-L326](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L308-L326) | 删除知识点及关联的依赖边 |
| `_add_dep()` | [L338-L377](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L338-L377) | 弹窗新增依赖关系 |
| `_ai_complete()` | [L392-L466](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L392-L466) | 调用 AI 完善知识点信息（异步线程） |
| `_ai_analyze_deps()` | [L510-L572](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L510-L572) | 调用 AI 分析依赖关系（异步线程） |
| `_save_files()` | [L611-L613](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/editor.py#L611-L613) | 持久化数据到 JSON 文件 |

### 5.2 Flask 路由函数 ([app.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py))

| 函数 | 行号 | 说明 |
|------|------|------|
| `load_json(filename)` | [L9-L14](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L9-L14) | 工具函数，加载 data 目录下的 JSON 文件 |
| `index()` | [L17-L42](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L17-L42) | 首页视图，按学科聚合统计 |
| `subject_page(subject_name)` | [L45-L76](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L45-L76) | 学科页视图，按领域分组 |
| `topic_detail(topic_id)` | [L79-L120](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L79-L120) | 知识点详情视图，查询前置/后继 |
| `graph_view()` | [L123-L131](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L123-L131) | 图谱页视图 |
| `api_topics()` | [L134-L139](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L134-L139) | API：获取所有知识点 |
| `api_dependencies()` | [L142-L147](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L142-L147) | API：获取所有依赖 |
| `api_stats()` | [L150-L169](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/app.py#L150-L169) | API：获取统计数据 |

### 5.3 前端核心函数 ([graph.js](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js))

| 函数 | 行号 | 说明 |
|------|------|------|
| `init()` | [L35-L72](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L35-L72) | 初始化节点、边、学科过滤器 |
| `simulate()` | [L209-L252](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L209-L252) | 力导向物理模拟（斥力 + 弹簧力 + 中心引力） |
| `draw()` | [L254-L303](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L254-L303) | 绘制循环：边 → 节点 → 标签 |
| `showPanel(node)` | [L74-L201](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L74-L201) | 显示侧边详情面板，递归计算完整前置/后继链 |
| `resize()` | [L29-L33](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L29-L33) | 适配设备像素比，处理 HiDPI 屏幕 |

### 5.4 验证函数 ([scripts/validate.py](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py))

| 函数 | 行号 | 说明 |
|------|------|------|
| `validate_topics(data)` | [L40-L69](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L40-L69) | 验证知识点数据，返回有效 ID 集合 |
| `validate_dependencies(data, topic_ids)` | [L72-L96](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L72-L96) | 验证依赖关系数据 |
| `validate_clusters(data)` | [L99-L116](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L99-L116) | 验证聚类数据 |
| `validate_curricula(data)` | [L119-L141](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L119-L141) | 验证课程标准数据 |
| `validate_manifest()` | [L144-L161](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L144-L161) | 验证 manifest 及文件哈希 |
| `sha256(filepath)` | [L23-L28](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/scripts/validate.py#L23-L28) | 计算文件 SHA256 哈希 |

---

## 6. 数据模型与 Schema

### 6.1 知识点 (Topic)

**文件**：[data/topics.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/data/topics.json)
**Schema**：[schema/topics.schema.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/schema/topics.schema.json)

```json
{
  "version": "0.1.0",
  "topicCount": 19,
  "topics": [
    {
      "id": "10378941",             // 8位数字字符串，唯一标识
      "type": "CONCEPTUAL",         // 类型枚举
      "subject": "Mathematics",     // 学科
      "domain": "集合与常用逻辑用语", // 领域/章节
      "name": "自然数",              // 知识点名称
      "description": "...",          // 详细描述（中文，100-200字）
      "age": 15,                     // 学习年龄
      "centrality": 0.9,             // 中心度 0-1
      "evidence": [...],             // 学习目标（字符串数组）
      "assessmentPrompt": "...",     // 评估提示
      "standards": ["rjb-math:1.1"]  // 课程标准编号
    }
  ]
}
```

**type 枚举值**：

| 值 | 含义 |
|----|------|
| `CONCEPTUAL` | 概念型 |
| `PROCEDURAL` | 程序型 |
| `REPRESENTATIONAL` | 表征型 |
| `LANGUAGE` | 语言型 |
| `META` | 元认知型 |

**subject 取值**：Mathematics, Physics, Chemistry, Biology, Chinese, English, History, Geography, Politics

### 6.2 依赖关系 (Dependency)

**文件**：[data/dependencies.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/data/dependencies.json)
**Schema**：[schema/dependencies.schema.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/schema/dependencies.schema.json)

```json
{
  "version": "0.1.0",
  "edgeCount": 26,
  "dependencies": [
    {
      "topicId": "16277537",        // 依赖方（学习方）
      "prerequisiteId": "10378941", // 被依赖方（前置知识）
      "strength": "hard",           // 依赖强度: hard / soft
      "reason": "自然数加减运算需要理解自然数的概念"
    }
  ]
}
```

**语义**：`topicId` 依赖 `prerequisiteId`，即学习 `topicId` 之前需要先掌握 `prerequisiteId`

**strength 枚举**：
- `hard`：必须先掌握
- `soft`：建议先掌握

### 6.3 聚类 (Cluster)

**文件**：[data/clusters.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/data/clusters.json)

```json
{
  "version": "0.1.0",
  "clusterCount": 0,
  "clusters": [
    {
      "subject": "Mathematics",
      "domain": "代数",
      "age": 15,
      "summary": "...",
      "topicIds": ["10378941", ...]
    }
  ]
}
```

### 6.4 课程标准 (Curriculum Standards)

**文件**：[data/curriculum-standards.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/data/curriculum-standards.json)

```json
{
  "curriculumCount": 0,
  "curricula": [
    {
      "slug": "rjb-math",
      "country": "CN",
      "name": "人教版高中数学",
      "version": "2019",
      "topics": [
        { "code": "A1.1", "key": "rjb-math:A1.1", "name": "集合的概念" }
      ]
    }
  ]
}
```

**标准编号格式**：`{slug}:{code}`，例如 `rjb-math:A1.1`

### 6.5 数据清单 (Manifest)

**文件**：[data/manifest.json](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/data/manifest.json)

```json
{
  "dataset": "My Mind",
  "taxonomyVersion": "v0.1",
  "generatedAt": null,
  "counts": {
    "topics": 0,
    "dependencies": 0,
    "curricula": 0,
    "curriculumStandards": 0,
    "topicStandardLinks": 0,
    "clusters": 0
  },
  "files": {
    "topics.json": { "sha256": "...", "size": 0 }
  }
}
```

---

## 7. 依赖关系图

### 7.1 模块依赖

```
editor.py ──┐
            ├──► data/*.json ◄── app.py
            │                      │
validate.py ─┘                      ├──► templates/*.html
                                    │
                                    └──► static/css + static/js
```

### 7.2 外部依赖 ([requirements.txt](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/requirements.txt))

| 包 | 用途 | 必需 |
|----|------|------|
| `flask>=3.0` | Web 框架 | 是（运行 Web 端） |
| `volcenginesdkarkruntime` | 火山引擎 AI SDK | 否（仅编辑器 AI 功能需要） |

### 7.3 运行时环境变量

| 变量 | 说明 |
|------|------|
| `ARK_API_KEY` | 火山引擎 API Key，用于 AI 辅助功能 |

---

## 8. 运行方式

### 8.1 环境准备

```bash
# 进入项目目录
cd MyMind

# 安装依赖
pip install -r requirements.txt
```

### 8.2 启动 Web 服务

```bash
python app.py
```

服务启动后访问：`http://localhost:1200`

**配置说明**：
- 监听地址：`0.0.0.0`
- 端口：`1200`
- Debug 模式：开启（开发环境）

### 8.3 启动桌面编辑器

```bash
python editor.py
```

**AI 功能配置**：
```bash
# Windows PowerShell
$env:ARK_API_KEY="your-api-key-here"

# 或设置系统环境变量后运行
python editor.py
```

### 8.4 运行数据验证

```bash
python scripts/validate.py
```

输出示例：
```
==================================================
My Mind - Data Validation
==================================================

[Topics]
  OK: topicCount matches: 19
  OK: 19 unique topic IDs validated

[Dependencies]
  OK: edgeCount matches: 26
  OK: 26 dependency edges validated

...

==================================================
ALL PASSED
```

---

## 9. API 接口

### GET `/api/topics`

获取所有知识点数据。

**响应示例**：
```json
{
  "version": "0.1.0",
  "topicCount": 19,
  "topics": [
    {
      "id": "10378941",
      "type": "CONCEPTUAL",
      "subject": "Mathematics",
      "name": "自然数",
      ...
    }
  ]
}
```

### GET `/api/dependencies`

获取所有依赖关系数据。

**响应示例**：
```json
{
  "version": "0.1.0",
  "edgeCount": 26,
  "dependencies": [
    {
      "topicId": "16277537",
      "prerequisiteId": "10378941",
      "strength": "hard",
      "reason": "..."
    }
  ]
}
```

### GET `/api/stats`

获取统计信息。

**响应示例**：
```json
{
  "topics": 19,
  "dependencies": 26,
  "subjects": {
    "Mathematics": 19
  },
  "version": "v0.1"
}
```

---

## 10. 开发与调试

### 10.1 新增知识点流程

1. 运行 `python editor.py` 打开编辑器
2. 在 Topics 标签页点击 "Add New"
3. 填写基本信息（名称、科目、领域等）
4. 点击 "AI Complete" 让 AI 自动完善描述、学习目标等字段
5. 点击 "Save" 保存

### 10.2 分析依赖关系流程

1. 在编辑器中创建至少 2 个知识点
2. 切换到 Dependencies 标签页
3. 点击 "AI Analyze" 自动分析依赖
4. 审核 AI 生成的依赖关系，手动调整或删除

### 10.3 数据一致性维护

每次数据变更后，运行验证脚本确保数据合法：

```bash
python scripts/validate.py
```

### 10.4 力导向图参数调优

在 [graph.js](file:///e:/Users/Administrator/Desktop/Workspace/MyMind/static/js/graph.js#L209-L252) 的 `simulate()` 函数中调整：

| 参数 | 默认值 | 含义 |
|------|--------|------|
| `k` | 0.0001 | 弹簧刚度系数 |
| `repulsion` | 400 | 节点间斥力强度 |
| `damping` | 0.7 | 速度阻尼系数 |
| 目标距离 | 80 | 边的平衡长度 |
| 中心引力系数 | 0.0001 | 向中心聚拢的力 |

### 10.5 常见问题

**Q: Web 端看不到数据？**
A: 检查 `data/topics.json` 是否存在且有数据，确认 `topicCount` 与实际数组长度一致。

**Q: AI 功能无响应？**
A: 检查 `ARK_API_KEY` 环境变量是否设置，确认网络可访问火山引擎 API。

**Q: 图谱页面节点重叠？**
A: 等待力导向模拟稳定，或点击 "Reset graph" 重置布局。也可调整 `simulate()` 中的斥力参数。

**Q: 新增知识点后 Web 端不刷新？**
A: 数据从文件读取，每次请求都会重新加载 JSON 文件，刷新页面即可。

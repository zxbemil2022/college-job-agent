# 🎓 CollegeJobAgent —— 大学生求职就业智能助手

> **四层技术架构 × 多Agent协作 × Skill热插拔**

基于 AI Agent + Skill 热插拔架构的大学生求职就业一站式智能平台。

---

## 🏗️ 架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                    终端接入层 (Presentation)                     │
│              Vue3 + TypeScript + Pinia + Element Plus           │
├─────────────────────────────────────────────────────────────────┤
│                   Agent 交互层 (Agent Layer)                     │
│   主 Agent (Orchestrator) ──→ 简历Agent / 面试Agent / 岗位Agent │
│              三层意图识别: 规则匹配 → 向量检索 → LLM推理          │
├─────────────────────────────────────────────────────────────────┤
│                   Skill 扩展层 (Skill Layer)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ 基础Skill   │  │ 大学生专属  │  │    通用工具Skill        │  │
│  │ (复用原有)  │  │ Skill       │  │                         │  │
│  │ • 简历解析  │  │ • 简历优化  │  │ • 网页搜索              │  │
│  │ • 人岗匹配  │  │ • 面试模拟  │  │ • 文件处理              │  │
│  │ • 面试题生  │  │ • Offer对比 │  │ • 邮件发送              │  │
│  │ • 评估报告  │  │ • 求职规划  │  │ • 数据可视化            │  │
│  │ • 沟通邮件  │  │             │  │                         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                   数据服务层 (Data Layer)                        │
│        FastAPI + SQLAlchemy + MySQL + JWT + Redis               │
│               Controller → Service → DAO → Model                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 项目结构

```
college-job-agent/
├── backend/                          # FastAPI 后端
│   ├── main.py                       # 应用主入口
│   ├── requirements.txt              # Python 依赖
│   └── app/
│       ├── api/                      # Controller 层
│       │   ├── schemas.py            # Pydantic Schema 定义
│       │   └── v1/
│       │       ├── auth.py           # 认证路由 (注册/登录)
│       │       ├── user.py           # 用户路由
│       │       ├── resume.py         # 简历路由 (CRUD + 上传)
│       │       ├── job.py            # 岗位路由 (搜索/推荐/详情)
│       │       ├── application.py    # 投递路由
│       │       ├── agent.py          # Agent 对话路由 ⭐
│       │       └── skills.py         # Skill 管理路由
│       ├── services/                 # Service 层
│       │       ├── auth_service.py   # 认证服务
│       │       ├── resume_service.py # 简历服务
│       │       ├── job_service.py    # 岗位服务
│       │       ├── application_service.py
│       │       └── agent_service.py  # Agent 调度服务 ⭐
│       ├── dao/                      # DAO 层
│       │       ├── base_dao.py       # 通用 DAO 基类
│       │       ├── user_dao.py
│       │       ├── resume_dao.py
│       │       ├── job_dao.py
│       │       ├── interview_dao.py
│       │       ├── application_dao.py
│       │       └── conversation_dao.py
│       ├── models/                   # Model 层 (6张核心表)
│       │       ├── user.py           # 用户表
│       │       ├── resume.py         # 简历表
│       │       ├── job.py            # 岗位表
│       │       ├── interview.py      # 面试表
│       │       ├── application.py    # 投递记录表
│       │       └── conversation.py   # 对话记录表
│       ├── agent/                    # Agent 核心
│       │       ├── intent_engine.py  # 三层意图识别引擎 ⭐
│       │       └── sub_agents.py     # 子Agent (简历/面试/岗位)
│       ├── skills/                   # Skill 热插拔系统 ⭐
│       │       ├── base_skill.py     # Skill 抽象基类
│       │       ├── skill_registry.py # Skill 注册表（热插拔核心）
│       │       ├── basic_skills.py   # 基础Skill (5个)
│       │       ├── college_skills.py # 大学生专属Skill (4个)
│       │       └── utility_skills.py # 通用工具Skill (4个)
│       └── core/                     # 核心配置
│           ├── config.py             # 全局配置
│           ├── database.py           # 数据库引擎
│           ├── security.py           # JWT 鉴权
│           ├── dependencies.py       # 依赖注入
│           ├── exceptions.py         # 异常处理
│           └── middleware.py         # 限流中间件
├── frontend/                         # Vue3 前端
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── main.ts                   # Vue3 主入口
│       ├── App.vue                   # 根组件（含侧边导航）
│       ├── types/index.ts            # TypeScript 类型定义
│       ├── api/index.ts              # Axios 封装 + JWT
│       ├── router/index.ts           # Vue Router + 路由守卫
│       ├── stores/
│       │   ├── user.ts               # 用户状态管理
│       │   └── chat.ts               # 聊天状态管理
│       └── views/
│           ├── LoginView.vue         # 登录页
│           ├── RegisterView.vue      # 注册页
│           ├── ChatView.vue          # AI 对话核心页 ⭐
│           ├── JobsView.vue          # 岗位搜索页
│           ├── ResumesView.vue       # 简历管理页
│           ├── ApplicationsView.vue  # 投递管理页
│           └── SkillsView.vue        # Skill 全景展示页 ⭐
└── sql/
    └── init.sql                      # 数据库建表脚本 (6张表)
```

---

## 🚀 快速启动

### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填写数据库连接、JWT密钥、OpenAI API Key

# 初始化数据库
mysql -u root -p < ../sql/init.sql

# 启动服务
python main.py
# 访问 http://localhost:8000/docs 查看 Swagger API 文档
```

### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
# 访问 http://localhost:5173
```

---

## 📊 数据库设计

6 张核心表：

| 表名 | 说明 | 核心字段 |
|------|------|----------|
| `users` | 用户表 | username, email, university, major, graduation_year |
| `resumes` | 简历表 | skills(JSON), education(JSON), ai_score, embedding_vector |
| `jobs` | 岗位表 | description, requirements(JSON), tags(JSON), source |
| `interviews` | 面试表 | questions(JSON), answers(JSON), ai_score, feedback(JSON) |
| `applications` | 投递记录表 | match_score, timeline(JSON), offer_detail(JSON) |
| `conversations` | 对话记录表 | intent, agent_name, skill_used, tokens_used |

---

## 🔌 API 接口概览

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 认证 | POST | `/api/v1/auth/register` | 用户注册 |
| 认证 | POST | `/api/v1/auth/login` | 用户登录 |
| 用户 | GET | `/api/v1/user/me` | 获取当前用户 |
| 用户 | PUT | `/api/v1/user/me` | 更新个人资料 |
| 简历 | POST | `/api/v1/resumes` | 创建简历 |
| 简历 | GET | `/api/v1/resumes` | 简历列表 |
| 简历 | GET | `/api/v1/resumes/{id}` | 简历详情 |
| 简历 | PUT | `/api/v1/resumes/{id}` | 更新简历 |
| 简历 | DELETE | `/api/v1/resumes/{id}` | 删除简历 |
| 简历 | POST | `/api/v1/resumes/upload` | 上传简历文件 |
| 岗位 | GET | `/api/v1/jobs` | 搜索岗位 |
| 岗位 | GET | `/api/v1/jobs/recommended` | 推荐岗位 |
| 岗位 | GET | `/api/v1/jobs/{id}` | 岗位详情 |
| 投递 | POST | `/api/v1/applications` | 提交投递 |
| 投递 | GET | `/api/v1/applications` | 投递列表 |
| 投递 | GET | `/api/v1/applications/{id}` | 投递详情 |
| 投递 | PUT | `/api/v1/applications/{id}/status` | 更新投递状态 |
| Agent | POST | `/api/v1/agent/chat` | **核心对话接口** |
| Agent | POST | `/api/v1/agent/chat/stream` | 流式对话 (SSE) |
| Skill | GET | `/api/v1/skills` | 查看所有Skill |
| Skill | GET | `/api/v1/skills/categories` | Skill分类统计 |

---

## 🤖 Agent 协作架构

```
用户消息
    │
    ▼
┌──────────────┐
│ 意图识别引擎  │  三层递进: 规则 → 向量 → LLM
└──────┬───────┘
       │ intent
       ▼
┌──────────────┐
│  主 Agent     │  Orchestrator
│  (编排器)     │
└──────┬───────┘
       │
  ┌────┼────────────────────┐
  │    │                    │
  ▼    ▼                    ▼
┌────┐ ┌────────┐  ┌──────────┐
│简历│ │面试    │  │岗位      │
│Agent│ │Agent  │  │Agent     │
└──┬─┘ └───┬────┘  └────┬─────┘
   │       │            │
   ▼       ▼            ▼
┌─────────────────────────────────┐
│        Skill 链执行              │
│  resume_optimize + job_match    │
│  interview_mock + web_search    │
│  offer_compare + eval_report    │
└─────────────────────────────────┘
```

---

## 🔌 Skill 热插拔系统 — 13 个可插拔 Skill

### 基础 Skill（复用原有招聘管理系统）

| Skill | 功能 |
|-------|------|
| `resume_parse` | 简历解析 - PDF/Word → 结构化数据 |
| `job_match` | 人岗匹配 - 多维评分算法 |
| `interview_question` | 面试题生成 - 按岗位智能出题 |
| `evaluation_report` | 评估报告 - 综合竞争力分析 |
| `communication_email` | 沟通邮件 - 求职邮件模板 |

### 大学生专属 Skill

| Skill | 功能 |
|-------|------|
| `resume_optimize` | **简历优化** - STAR法则改写 + AI评分 |
| `interview_mock` | **面试模拟** - 多类型真实模拟 + 即时反馈 |
| `offer_compare` | **Offer对比** - 5维度综合决策分析 |
| `career_plan` | **求职规划** - 短/中/长期发展路径 |

### 通用工具 Skill

| Skill | 功能 |
|-------|------|
| `web_search` | 网页搜索 - 实时招聘信息检索 |
| `file_processor` | 文件处理 - 格式互转 + OCR |
| `email_sender` | 邮件发送 - 批量 + 模板 |
| `data_visualizer` | 数据可视化 - 图表 + 看板 |

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| 后端框架 | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 (async) |
| 数据库 | MySQL 8.0 |
| 鉴权 | JWT (python-jose) + bcrypt |
| 限流 | slowapi |
| 向量检索 | ChromaDB + sentence-transformers |
| LLM | OpenAI API (GPT-4o) + LangChain |
| 前端框架 | Vue 3 + Composition API |
| 状态管理 | Pinia |
| UI 组件 | Element Plus |
| 图表 | ECharts + vue-echarts |
| 语言 | TypeScript |
| 构建 | Vite |

---

## 📝 开发说明

- **严格四层分层**: Controller → Service → DAO → Model，禁止跨层调用
- **异步优先**: 所有数据库操作使用 SQLAlchemy async 引擎
- **Skill 热插拔**: 新增 Skill 只需继承 `BaseSkill` 并注册到 `SkillRegistry`
- **意图扩展**: 在 `IntentEngine.RULE_PATTERNS` 添加新规则即可扩展意图识别
- **子Agent扩展**: 继承 `BaseSubAgent` 并在 `AgentService._get_agent()` 注册

---

## 📄 License

MIT License

# Vue + Python TodoList 应用

一个前后端分离的待办事项管理应用，前端使用 Vue 3 + TypeScript + Element Plus，后端使用 FastAPI + SQLAlchemy。应用支持账号登录、任务管理、子任务、重复任务、日历视图、复盘统计、专注模式和 AI 任务规划。

## 功能概览

### 账号与个人中心

- 用户注册、登录、退出登录
- JWT 登录态校验，未登录时自动跳转登录页
- 邮箱、用户名、头像展示
- 修改用户名和头像
- 修改密码
- 每个用户只看到自己的任务和专注记录

### 任务管理

- 创建、编辑、删除任务
- 标记任务完成或未完成
- 支持任务标题、备注、优先级、分类、开始/到期时间、结束时间
- 支持高、中、低优先级
- 支持自定义分类文本，默认包含学习、工作、生活、其他
- 支持每日重复和每周重复任务
- 根据用户时区判断“今天”“本周”“逾期”等状态
- 已完成任务显示完成状态和完成时间

### 子任务

- 每个任务可以创建多个子任务
- 子任务支持标题、到期时间、结束时间
- 支持子任务完成/未完成切换
- 支持删除子任务
- 子任务可以绑定专注记录

### 筛选、排序与搜索

- 筛选：全部、今天、本周、逾期、已完成
- 排序：按到期时间、优先级、创建时间
- 支持按任务标题和备注关键词搜索
- 重复任务会按规则参与今天、本周和日历展示

### 日历视图

- 月历方式展示任务分布
- 支持上月、下月、回到本月
- 显示本月任务实例数、已完成数、未完成数
- 根据每天任务数量显示密度
- 点击日期查看当天任务详情
- 支持重复任务在对应日期展开显示

### 复盘视图

- 展示本周完成率和逾期率
- 展示近 84 天每日完成热力图
- 展示近 7 天或近 30 天专注时长趋势
- 汇总选定周期内的专注分钟数

### 专注模式

- 内置番茄钟计时器
- 可配置专注时长和休息时长
- 支持开始、暂停、重置、跳过当前阶段
- 可选择绑定任务或子任务
- 专注结束后写入后端记录
- 统计本周累计专注时长和每日专注时长
- 会把旧版本地专注记录迁移到后端

### AI 任务规划

- 输入规划需求、规划天数、每日可投入小时数和补充说明
- 后端会读取当前用户的任务和子任务上下文
- 调用配置的 AI 服务生成：
  - 总体建议
  - 排期策略
  - 每日时间块安排
  - 任务拆分建议
  - 风险提醒
  - 需要用户确认的问题
- 需要在后端环境变量中配置 `OPENAI_API_KEY`

### 界面体验

- Element Plus 中文界面
- 响应式布局，适配桌面和移动端
- 支持浅色/深色主题切换
- 顶部快捷入口：新建任务、日历、复盘、AI 规划、搜索、专注模式、用户菜单

## 技术栈

### 前端

- Vue 3
- TypeScript
- Vite
- Vue Router
- Pinia
- Element Plus
- Axios
- Day.js

### 后端

- FastAPI
- SQLAlchemy 2.0
- SQLite，生产环境可配置 PostgreSQL
- Pydantic v2
- python-jose
- passlib + bcrypt
- OpenAI SDK，默认可配置为 DeepSeek 兼容接口

## 项目结构

```text
m1/
├─ backend/
│  ├─ app/
│  │  ├─ api/v1/          # auth、todos、focus、ai 接口
│  │  ├─ core/            # 配置、数据库、安全工具
│  │  ├─ models/          # SQLAlchemy 模型
│  │  ├─ schemas/         # Pydantic schemas
│  │  ├─ services/        # 业务逻辑
│  │  └─ main.py          # FastAPI 入口
│  ├─ requirements.txt
│  ├─ .env.development
│  └─ todos.db
├─ frontend/
│  ├─ src/
│  │  ├─ api/             # 前端 API 封装
│  │  ├─ components/      # 通用组件
│  │  ├─ stores/          # Pinia stores
│  │  ├─ types/           # TypeScript 类型
│  │  ├─ utils/           # 日期等工具函数
│  │  ├─ views/           # 页面视图
│  │  ├─ App.vue
│  │  ├─ main.ts
│  │  └─ router.ts
│  ├─ package.json
│  └─ vite.config.ts
├─ run.bat                # 一键启动前后端
├─ setup.bat
├─ start.bat
└─ 一键启动.bat
```

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- npm

### 一键启动

Windows 下可以直接运行：

```bat
run.bat
```

脚本会自动启动：

- 后端：`http://localhost:8000`
- 前端：`http://localhost:5173`

### 手动启动后端

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端接口文档：

- Swagger：`http://localhost:8000/docs`
- OpenAPI JSON：`http://localhost:8000/openapi.json`
- 健康检查：`http://localhost:8000/health`

### 手动启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在：

```text
http://localhost:5173
```

## 环境变量

后端默认读取 `backend/.env.development`。

常用配置：

```env
APP_ENV=development
DATABASE_URL=sqlite:///./todos.db
JWT_SECRET_KEY=please-change-this-in-env
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-v4-flash
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

说明：

- `OPENAI_API_KEY` 为空时，AI 规划接口会返回未配置错误。
- `OPENAI_BASE_URL` 和 `OPENAI_MODEL` 可以换成其他兼容 OpenAI SDK 的服务。
- 生产环境应修改 `JWT_SECRET_KEY`，不要使用默认值。

## 页面路由

| 路径 | 功能 |
| --- | --- |
| `/login` | 登录 |
| `/register` | 注册 |
| `/` | 任务列表首页 |
| `/todo/new` | 新建任务 |
| `/todo/:id/edit` | 编辑任务 |
| `/calendar` | 日历视图 |
| `/review` | 复盘视图 |
| `/assistant` | AI 任务规划 |
| `/profile` | 用户中心 |

## API 端点

基础地址：

```text
http://localhost:8000/api/v1
```

### 认证

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| POST | `/auth/register` | 注册用户并返回 token |
| POST | `/auth/login` | 登录并返回 token |
| GET | `/auth/me` | 获取当前用户信息 |
| PUT | `/auth/profile` | 更新用户名和头像 |
| PUT | `/auth/password` | 修改密码 |

### 任务

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| GET | `/todos` | 获取任务列表，支持筛选、排序和搜索 |
| POST | `/todos` | 创建任务 |
| GET | `/todos/{todo_id}` | 获取单个任务 |
| PUT | `/todos/{todo_id}` | 更新任务 |
| DELETE | `/todos/{todo_id}` | 删除任务 |
| POST | `/todos/{todo_id}/toggle` | 切换任务完成状态 |

`GET /todos` 查询参数：

- `filter`：`all`、`today`、`week`、`overdue`、`completed`
- `sort`：`dueDate`、`priority`、`createdAt`
- `keyword`：标题或备注关键词
- `timezone`：例如 `+08:00`

### 子任务

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| POST | `/todos/{todo_id}/subtasks` | 创建子任务 |
| PUT | `/todos/{todo_id}/subtasks/{subtask_id}` | 更新子任务 |
| POST | `/todos/{todo_id}/subtasks/{subtask_id}/toggle` | 切换子任务完成状态 |
| DELETE | `/todos/{todo_id}/subtasks/{subtask_id}` | 删除子任务 |

### 专注记录

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| GET | `/focus/sessions?days=30` | 获取最近专注记录 |
| POST | `/focus/sessions` | 创建专注记录，可绑定任务或子任务 |

### AI 规划

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| POST | `/ai/plan` | 基于当前任务生成 AI 排期建议 |

## 构建生产版本

### 前端

```bash
cd frontend
npm run build
```

构建产物位于：

```text
frontend/dist
```

### 后端

```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 常见问题

### 端口被占用

修改启动命令中的端口，或关闭占用 `8000`、`5173` 的进程。

### 前端请求失败

确认后端已经启动，并且 `backend/.env.development` 中的 CORS 配置包含前端地址。

### AI 规划不可用

确认 `OPENAI_API_KEY` 已配置，并且 `OPENAI_BASE_URL`、`OPENAI_MODEL` 对应的服务可用。

### 数据库字段缺失

应用启动时会对 SQLite 的旧表做轻量补字段处理。如果本地数据不重要，可以删除 `backend/todos.db` 后重新启动。

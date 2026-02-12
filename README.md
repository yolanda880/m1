# Vue + Python TodoList 应用

一个功能完整的待办事项管理应用，使用 Vue 3 + TypeScript 前端和 FastAPI Python 后端构建。

## 功能特性

### 核心功能
- ✅ 创建、编辑、删除任务
- ✅ 标记任务完成/未完成
- ✅ 任务优先级（高/中/低）
- ✅ 任务分类（学习/工作/生活/其他）
- ✅ 到期时间和结束时间
- ✅ 任务备注
- ✅ 重复任务（每天/每周）

### 筛选和排序
- ✅ 筛选：全部/今天/本周/已逾期/已完成
- ✅ 排序：按到期日期/优先级/创建时间
- ✅ 智能重复任务匹配

### UI 特性
- ✅ 深色/浅色主题切换
- ✅ 优先级彩色标签
- ✅ 逾期任务高亮
- ✅ 已完成任务删除线
- ✅ 响应式设计（移动端适配）
- ✅ 中文界面

## 技术栈

### 前端
- **框架**: Vue 3 + TypeScript (Composition API)
- **构建工具**: Vite
- **状态管理**: Pinia
- **UI 组件库**: Element Plus
- **路由**: Vue Router
- **HTTP 客户端**: Axios
- **日期处理**: Day.js

### 后端
- **框架**: FastAPI
- **数据库**: SQLite
- **ORM**: SQLAlchemy 2.0
- **数据验证**: Pydantic v2

## 项目结构

```
m1/
├── backend/                  # Python 后端
│   ├── app/
│   │   ├── api/v1/          # API 路由
│   │   ├── core/            # 核心配置
│   │   ├── models/          # 数据库模型
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # 业务逻辑
│   │   └── main.py          # 应用入口
│   ├── requirements.txt
│   └── .env.development
│
└── frontend/                 # Vue 3 前端
    ├── src/
    │   ├── api/             # API 客户端
    │   ├── components/      # Vue 组件
    │   ├── stores/          # Pinia stores
    │   ├── types/           # TypeScript 类型
    │   ├── utils/           # 工具函数
    │   ├── views/           # 页面组件
    │   ├── App.vue
    │   ├── main.ts
    │   └── router.ts
    ├── package.json
    └── vite.config.ts
```

## 快速开始

### 前置要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境：
```bash
python -m venv venv
```

3. 激活虚拟环境：
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

4. 安装依赖：
```bash
pip install -r requirements.txt
```

5. 启动后端服务器：
```bash
uvicorn app.main:app --reload --port 8000
```

后端将运行在 `http://localhost:8000`

API 文档：`http://localhost:8000/docs`

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

前端将运行在 `http://localhost:5173`

## API 端点

### 基础 URL
`http://localhost:8000/api/v1`

### 端点列表

| 方法 | 路径 | 功能 | 参数 |
|------|------|------|------|
| GET | `/todos` | 获取任务列表 | `?filter=all&sort=createdAt&timezone=+08:00` |
| POST | `/todos` | 创建任务 | Body: TodoCreate |
| GET | `/todos/{id}` | 获取单个任务 | - |
| PUT | `/todos/{id}` | 更新任务 | Body: TodoUpdate |
| DELETE | `/todos/{id}` | 删除任务 | - |
| POST | `/todos/{id}/toggle` | 切换完成状态 | - |

## 使用说明

### 创建任务
1. 点击"新建任务"按钮
2. 填写任务信息：
   - 标题（必填）
   - 备注（可选）
   - 优先级（高/中/低）
   - 分类（学习/工作/生活/其他）
   - 到期时间（可选）
   - 结束时间（可选）
   - 重复设置（不重复/每天/每周）
3. 点击"创建"保存

### 筛选任务
- **全部**：显示所有任务
- **今天**：显示今天到期的任务（包括重复任务）
- **本周**：显示本周内到期的任务
- **已逾期**：显示已过期且未完成的任务（不包括重复任务）
- **已完成**：显示已完成的任务

### 排序任务
- **按到期日期**：按到期时间排序，无日期的排在最后
- **按优先级**：高优先级在前
- **按创建时间**：最新创建的在前

### 重复任务
- **每天重复**：任务每天都会出现在"今天"筛选中
- **每周重复**：选择星期几，任务会在对应日期出现
- 重复任务不会显示在"已逾期"筛选中

### 主题切换
点击右上角的太阳/月亮图标切换深色/浅色主题

## 开发

### 后端开发
- 修改代码后，uvicorn 会自动重载
- 访问 `http://localhost:8000/docs` 查看 Swagger API 文档
- 数据库文件：`backend/todos.db`

### 前端开发
- 修改代码后，Vite 会自动热更新
- 使用 Vue DevTools 调试
- Element Plus 组件自动导入

## 构建生产版本

### 后端
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 前端
```bash
cd frontend
npm run build
```

构建产物在 `frontend/dist` 目录

## 故障排除

### 后端问题
- **端口被占用**：修改启动命令中的端口号
- **数据库错误**：删除 `todos.db` 文件重新创建
- **CORS 错误**：检查 `.env.development` 中的 CORS 配置

### 前端问题
- **API 连接失败**：确保后端服务器正在运行
- **依赖安装失败**：尝试删除 `node_modules` 和 `package-lock.json` 重新安装
- **构建失败**：检查 TypeScript 类型错误

## 许可证

MIT License

## 作者

Created with Claude Code

# BaseHub API

基于 Python + FastAPI + SQLAlchemy + SQLite/PostgreSQL 构建的现代化通用后端 API 服务框架。
本项目是一个“后端脚手架”，提供了核心的基础设施（用户系统、认证、配置、日志、异常处理、自动化测试），您可以随时在此基础上增加新的业务模块。

## 🛠 技术栈

*   **框架**: FastAPI (Python 3.9+)
*   **数据库 ORM**: SQLAlchemy 2.0
*   **数据库迁移**: Alembic
*   **数据校验**: Pydantic v2
*   **认证**: JWT (JSON Web Tokens) & bcrypt 密码哈希
*   **测试**: pytest & httpx
*   **服务器**: Uvicorn

## 📁 项目结构

```text
backend/
├── app/
│   ├── main.py                # FastAPI 入口文件与全局异常处理
│   ├── core/                  # 核心配置 (Config, Database, Security, Logger)
│   ├── models/                # SQLAlchemy 数据模型
│   ├── schemas/               # Pydantic 验证模型 (Request & Response)
│   ├── api/                   # API 路由
│   │   ├── deps.py            # 全局依赖 (数据库 Session, 当前用户获取)
│   │   └── v1/                # API v1 版本路由 (Health, Auth, Users)
│   ├── services/              # 复杂业务逻辑层 (预留)
│   └── utils/                 # 工具函数层 (预留)
├── alembic/                   # 数据库迁移脚本目录
├── tests/                     # 自动化测试目录
├── .env                       # 环境变量配置文件
├── alembic.ini                # Alembic 配置文件
└── requirements.txt           # 项目依赖清单
```

## 🚀 快速开始

### 1. 环境准备

建议使用 Python 虚拟环境：

```bash
# 创建并激活虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置与迁移

项目默认使用 SQLite (`app.db`) 作为开发数据库，您可以在 `.env` 文件中修改 `DATABASE_URL` 切换为 PostgreSQL 等其他数据库。

执行数据库迁移（建表）：

```bash
alembic upgrade head
```

*(如果后续您修改了 `app/models/` 下的模型，需要生成新的迁移脚本：`alembic revision --autogenerate -m "修改说明"`，然后再执行 `alembic upgrade head`)*

### 3. 启动服务

**方法一：本地启动**

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**方法二：Docker 启动（推荐用于隔离环境测试或部署）**

项目内置了 Dockerfile，您可以通过以下命令快速打包并运行容器：

```bash
# 1. 在 backend/ 目录下构建 Docker 镜像
docker build -t base-hub-api .

# 2. 运行 Docker 容器（将容器内的 8000 端口映射到宿主机的 8000 端口）
docker run -d -p 8000:8000 --name base-hub-container base-hub-api
```

服务启动后：
*   **API 接口**: `http://127.0.0.1:8000/api/v1/...`
*   **交互式 API 文档 (Swagger UI)**: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
*   **备用 API 文档 (ReDoc)**: [http://127.0.0.1:8000/api/v1/redoc](http://127.0.0.1:8000/api/v1/redoc)

## 🧪 自动化测试

项目使用 `pytest` 编写了涵盖核心流程的自动化测试用例，位于 `tests/` 目录下。测试会使用内存中的 SQLite 数据库，不会影响您的开发数据。

运行测试：

```bash
# 确保在虚拟环境下运行
PYTHONPATH=. pytest tests/ -v
```

## 📚 API 模块文档

### 文章管理 (Articles)

文章模块提供轻量级文章发布功能，支持用户创建、查看、修改和删除文章。

#### 数据模型

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| title | String | 文章标题（必填） |
| content | Text | 文章正文（必填） |
| author_id | Integer | 作者ID（外键关联 users.id） |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

#### API 接口

| 方法 | 路径 | 描述 | 认证要求 |
|------|------|------|----------|
| POST | `/api/v1/articles/` | 创建新文章 | 需登录 |
| GET | `/api/v1/articles/` | 分页获取文章列表 | 免登录 |
| GET | `/api/v1/articles/{id}` | 获取文章详情 | 免登录 |
| PUT | `/api/v1/articles/{id}` | 修改文章 | 需登录（仅作者） |
| DELETE | `/api/v1/articles/{id}` | 删除文章 | 需登录（仅作者） |

#### 接口详情

**POST /api/v1/articles/**
- 创建新文章，当前登录用户自动设为作者
- 请求体：`{"title": "文章标题", "content": "文章内容"}`
- 响应：完整的文章对象（包含作者信息）

**GET /api/v1/articles/**
- 分页获取所有文章列表
- 查询参数：`skip`（偏移量，默认0）、`limit`（每页数量，默认10，最大100）
- 响应：文章列表

**GET /api/v1/articles/{id}**
- 根据 ID 获取文章详情
- 响应：完整的文章对象（包含作者信息）

**PUT /api/v1/articles/{id}**
- 修改文章，只能修改自己创建的文章
- 请求体：`{"title": "新标题", "content": "新内容"}`（字段可选）
- 权限控制：非作者返回 403 Forbidden

**DELETE /api/v1/articles/{id}**
- 删除文章，只能删除自己创建的文章
- 权限控制：非作者返回 403 Forbidden

## 💡 如何添加新模块？

如果您想添加一个新模块（例如：文章管理 `articles`）：

1.  在 `app/models/` 下创建 `article.py` 定义数据库表。
2.  在 `app/schemas/` 下创建 `article.py` 定义 Pydantic 数据模型。
3.  生成并执行数据库迁移 (`alembic revision --autogenerate` -> `alembic upgrade head`)。
4.  在 `app/api/v1/` 下创建 `articles.py` 编写路由接口。
5.  如果需要鉴权，在路由函数中注入 `current_user: User = Depends(get_current_user)`。
6.  在 `app/main.py` 中将新的 router 注册到 `app` 中。
7.  在 `tests/` 下编写对应的测试用例。
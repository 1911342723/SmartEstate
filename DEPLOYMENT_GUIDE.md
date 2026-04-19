# SmartEstate 部署启动教程

本文档覆盖两种启动方式：

- 本地开发启动：适合日常开发、接口联调、页面调试。
- Docker 一键部署：适合演示环境、测试环境、快速交付。

## 1. 项目结构说明

当前项目由以下服务组成：

- `frontend`：React + Vite 前端，开发端口 `5173`。
- `backend`：FastAPI 后端，服务端口 `8000`。
- `postgres`：PostgreSQL 16 + PostGIS + pgvector。
- `redis`：缓存与 Celery 消息中间件。
- `celery-worker`：异步任务执行器。

默认访问地址：

- 前端首页：`http://localhost:5173`
- 后端接口文档：`http://localhost:8000/docs`
- 后端健康检查：`http://localhost:8000/health`

## 2. 部署前准备

### 2.1 软件要求

本地开发建议准备以下环境：

- Python `3.11`
- Node.js `20.x`
- npm `10+`
- Docker Desktop

如果只使用 Docker 部署，则至少需要：

- Docker Desktop
- Docker Compose Plugin

### 2.2 环境变量文件

根目录已提供 `.env.example`，先复制为 `.env`：

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

至少需要检查并修改以下配置：

```env
APP_NAME=SmartEstate
DEBUG=true

AI__API_KEY=你的大模型接口密钥
AI__API_BASE=你的大模型接口地址
AI__DEFAULT_MODEL=模型名称

EMBEDDING__API_KEY=你的向量接口密钥
EMBEDDING__API_BASE=你的向量接口地址
EMBEDDING__MODEL=向量模型名称
EMBEDDING__DIMENSIONS=1024

SECRET_KEY=请替换为正式随机密钥
```

说明：

- `AI__*` 和 `EMBEDDING__*` 主要影响 AI 对话、分析、知识库等能力。
- 若未正确配置 AI 密钥，核心 CRUD 功能通常仍可启动，但相关 AI 模块会报错。
- 正式环境务必将 `DEBUG=false`，并更换 `SECRET_KEY`。

## 3. 方案一：本地开发启动

这种方式最适合开发。推荐做法是：数据库和 Redis 用 Docker 跑，本地直接运行前后端代码。

### 3.1 启动基础依赖

在项目根目录执行：

```bash
docker compose up -d postgres redis
```

注意：`docker-compose.yml` 中 PostgreSQL 映射到宿主机的端口是 `5434`，不是默认的 `5432`。

因此，本地运行后端时，需要在 `.env` 中补充或确认以下配置：

```env
DATABASE__HOST=localhost
DATABASE__PORT=5434
DATABASE__USER=postgres
DATABASE__PASSWORD=postgres
DATABASE__NAME=smart_estate

REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2
```

### 3.2 启动后端

进入后端目录并安装依赖：

Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

启动 FastAPI：

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

说明：

- 当前项目在 `DEBUG=true` 时会自动执行建库、建扩展、建表。
- 首次启动时还会自动写入示例数据。
- 首次启动耗时会比平时长，这是正常现象。

### 3.3 启动 Celery 异步任务

如果你要验证账单生成、巡检派发、消息队列等异步能力，再单独启动 Worker：

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
celery -A celery_worker.celery_app worker --beat --loglevel=info
```

如果当前只是联调普通接口或页面，可先不启动 Celery。

### 3.4 启动前端

```powershell
cd frontend
npm install
npm run dev
```

说明：

- 前端开发服务器默认监听 `5173`。
- `vite.config.ts` 已将 `/api` 代理到 `http://localhost:8000`。
- 所以前端开发时无需额外修改接口地址。

### 3.5 本地开发访问入口

- 前端：`http://localhost:5173`
- 后端 Swagger：`http://localhost:8000/docs`
- 后端健康检查：`http://localhost:8000/health`
- 管理端大盘：`http://localhost:5173/admin-dashboard`

### 3.6 演示账号

前端登录页内置了快捷登录按钮，可直接使用以下演示账号：

- `admin / 123456`
- `manager / 123456`
- `staff / 123456`

如果你修改过本地数据库或重置过用户密码，请以实际数据库数据为准。

## 4. 方案二：Docker 一键部署

该方案适合快速部署整套环境。

当前仓库的 Dockerfile 已默认切到国内常用镜像源：

- Docker 基础镜像使用 `docker.m.daocloud.io`
- Debian `apt` 使用清华源
- Python `pip` 使用清华源
- Node.js `npm` 使用 `npmmirror`

如果远程机器仍然拉取超时，通常就是宿主机 Docker 网络本身有问题，需要额外配置 Docker daemon 的镜像加速。

### 4.1 启动全部服务

在项目根目录执行：

```bash
docker compose up -d --build
```

Windows 用户也可以直接双击根目录脚本：

```bat
一键启动Docker部署.cmd
```

脚本会自动完成以下动作：

- 检查 `docker` / `docker compose` 是否可用
- 若根目录缺少 `.env`，自动从 `.env.example` 复制
- 自动将根目录 `.env` 中的 `DEBUG` 调整为 `false`
- 执行 `docker compose up -d --build`

启动完成后包含以下容器：

- `smartestate-db`
- `smartestate-redis`
- `smartestate-backend`
- `smartestate-celery`
- `smartestate-frontend`

### 4.2 查看运行状态

```bash
docker compose ps
```

查看日志：

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f celery-worker
```

### 4.3 Docker 部署访问入口

- 前端：`http://localhost:5173`
- 后端文档：`http://localhost:8000/docs`
- 后端健康检查：`http://localhost:8000/health`

说明：

- Docker 模式下，前端由 Nginx 托管。
- Nginx 已将 `/api/` 代理到 `backend:8000`。
- SSE 流式接口已关闭代理缓冲，聊天和流式输出场景可直接使用。

## 5. 初始化机制说明

当前项目的初始化行为如下：

- PostgreSQL 容器启动时会执行 `docker/init-db.sql`，创建 `postgis`、`vector`、`uuid-ossp` 扩展。
- 后端在开发模式下会自动创建数据库、创建表结构。
- 后端首次启动时还会自动写入示例业务数据与部分知识库数据。

如果你是第一次启动项目，通常不需要手工建表。

## 6. 常用运维命令

停止服务：

```bash
docker compose down
```

停止并删除数据卷：

```bash
docker compose down -v
```

仅重启后端：

```bash
docker compose restart backend
```

仅重建前端：

```bash
docker compose up -d --build frontend
```

## 7. 常见问题

### 7.1 后端连不上数据库

优先检查 `.env` 中的数据库端口是否正确：

- 本地跑后端 + Docker 跑数据库：应使用 `5434`
- 容器内服务互联：应使用 `5432`

### 7.2 前端页面能打开，但接口报错

优先检查：

- 后端是否已成功启动
- `http://localhost:8000/health` 是否返回正常
- `.env` 中 AI 配置是否缺失，导致相关接口初始化失败

### 7.3 首次启动很慢

这是正常现象，常见原因包括：

- Docker 首次拉取镜像
- Python / Node 首次安装依赖
- 后端首次自动建库、建表、写入示例数据

### 7.4 Docker 可以跑，但不建议直接当正式生产方案

当前仓库中的 `docker-compose.yml` 更接近开发/演示环境，原因包括：

- 后端容器命令仍启用了 `--reload`
- 后端挂载了源码目录 `./backend:/app`
- 默认 `DEBUG=true`

如果要上正式生产环境，至少应调整为：

- `DEBUG=false`
- 移除 `--reload`
- 取消源码挂载
- 使用更强的 `SECRET_KEY`
- 按实际情况接入外部数据库、Redis、反向代理与 HTTPS

## 8. 推荐启动顺序

### 本地开发推荐顺序

1. 复制并修改 `.env`
2. 启动 `postgres` 和 `redis`
3. 启动后端
4. 按需启动 Celery Worker
5. 启动前端

### Docker 推荐顺序

1. 复制并修改 `.env`
2. 执行 `docker compose up -d --build`
3. 访问前端和接口文档确认服务状态

## 9. 相关文档

- 快速启动：`QUICK_START.md`
- 数据大盘说明：`DASHBOARD_GUIDE.md`

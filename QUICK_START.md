# 快速启动指南

完整部署说明请查看 `DEPLOYMENT_GUIDE.md`。

## 前端入口说明

项目当前有 3 个前端入口：

1. 管理后台（PC 端）：`http://localhost:5173/login`
2. 员工端（H5 端）：`http://localhost:5173/staff/login`
3. 用户端 / 业主端（H5 端）：`http://localhost:5173/owner/login`

如果你问的“用户端”是住户使用的页面，对应的就是业主端：

```text
http://localhost:5173/owner/login
```

业主登录后主页入口是：

```text
http://localhost:5173/owner
```

## Windows 一键启动脚本

如果你在 Windows 机器上直接双击启动，优先使用项目根目录下这些脚本：

- `一键启动开发环境.cmd`：自动打开基础依赖、后端、前端 3 个窗口。
- `启动基础依赖.cmd`：启动 PostgreSQL 和 Redis。
- `启动后端.cmd`：启动 FastAPI 后端。
- `启动前端.cmd`：启动 Vite 前端。
- `启动Celery.cmd`：启动 Celery Worker 和 Beat。

这些脚本具备以下特性：

- 使用项目内相对路径，不依赖固定盘符。
- 支持中文目录路径。
- 失败时窗口会停留，不会一闪而过。
- 后端会优先使用 `backend\venv` 或 `backend\.venv`。
- 前端在缺少 `node_modules` 时会自动执行 `npm install`。

## 数据库初始化

### 方式一：本地开发模式自动初始化

当前项目后端在 `DEBUG=true` 时，启动后会自动完成以下操作：

1. 自动创建数据库 `smart_estate`（如果不存在）
2. 自动创建扩展 `postgis` 和 `vector`
3. 自动创建所有业务表
4. 自动写入示例数据

也就是说，本地开发最常见的初始化方式就是：

1. 先启动 PostgreSQL 和 Redis
2. 再启动后端

后端第一次启动时会自动初始化数据库。

如果你使用的是项目里的 Windows 脚本，直接双击：

- `启动基础依赖.cmd`
- `启动后端.cmd`

如果你想把当前正在使用的数据库导出成初始化文件，可直接双击：

- `导出当前数据库初始化文件.cmd`

脚本会在 `docker/` 目录下生成：

- `current-db.full.sql`：完整库快照（含结构和数据）
- `current-db.data.sql`：仅数据初始化文件（适合回灌演示数据）

就会走这套自动初始化流程。

### 方式二：Docker 初始化

如果你使用 `docker compose`，数据库容器启动时会先执行 `docker/init-db.sql`：

1. 创建 `postgis`
2. 创建 `vector`
3. 创建 `uuid-ossp`

但业务表本身仍然主要依赖后端启动后的自动建表逻辑完成。

因此 Docker 下的推荐顺序仍然是：

1. 启动 `postgres` 和 `redis`
2. 启动 `backend`
3. 让后端自动建库、建表并写入示例数据

### 本地数据库连接配置

本地运行后端时，默认读取的是 `backend/.env`，关键配置如下：

```env
DATABASE__HOST=localhost
DATABASE__PORT=5434
DATABASE__USER=postgres
DATABASE__PASSWORD=postgres
DATABASE__NAME=smart_estate
```

注意：

- `5434` 是宿主机映射端口
- Docker 容器内部 PostgreSQL 端口仍然是 `5432`
- 如果端口配错，后端会连不上数据库

## 后端启动

1. 启动后端服务：
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. 访问API文档：
```
http://localhost:8000/docs
```

## 前端启动

1. 安装依赖（首次运行）：
```bash
cd frontend
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```

3. 访问应用：
```
http://localhost:5173
```

## 访问数据大盘

1. 登录系统
2. 点击左侧菜单"管理端大盘"
3. 或直接访问：`http://localhost:5173/admin-dashboard`

## 新增功能

- ✅ SVG图标替代emoji
- ✅ 管理端数据大盘页面
- ✅ 实时统计数据展示
- ✅ 工单趋势图表
- ✅ 工单分类分布
- ✅ 财务收支趋势
- ✅ 增长率计算
- ✅ 日期范围筛选

详细文档请查看 `DASHBOARD_GUIDE.md`

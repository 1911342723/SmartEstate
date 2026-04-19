# Docker 数据库部署命令文档

本文档只覆盖数据库相关的 Docker 部署与运维命令，适用于当前项目的 PostgreSQL + PostGIS + pgvector 环境。

## 1. 当前数据库配置

项目数据库服务定义在 [docker-compose.yml](docker-compose.yml) 中：

- 服务名：`postgres`
- 容器名：`smartestate-db`
- 数据库名：`smart_estate`
- 用户名：`postgres`
- 密码：`postgres`
- 宿主机端口：`5434`
- 容器内端口：`5432`

初始化文件：

- 结构扩展初始化：[docker/init-db.sql](docker/init-db.sql)
- 数据库镜像定义：[docker/Dockerfile.db](docker/Dockerfile.db)

## 2. 启动数据库

在项目根目录执行。

### 只启动数据库

```bash
docker compose up -d postgres
```

### 启动数据库和 Redis

```bash
docker compose up -d postgres redis
```

### 重新构建数据库镜像后启动

```bash
docker compose up -d --build postgres
```

## 3. 查看数据库状态

### 查看容器状态

```bash
docker compose ps postgres
```

### 查看数据库日志

```bash
docker compose logs -f postgres
```

### 查看健康检查状态

```bash
docker inspect --format="{{json .State.Health}}" smartestate-db
```

## 4. 连接数据库

### 从宿主机连接

如果你本机安装了 `psql`：

```bash
psql -h 127.0.0.1 -p 5434 -U postgres -d smart_estate
```

### 进入容器后连接

```bash
docker exec -it smartestate-db psql -U postgres -d smart_estate
```

### 查看当前数据库列表

```bash
docker exec smartestate-db psql -U postgres -d postgres -c "\l"
```

### 查看当前表列表

```bash
docker exec smartestate-db psql -U postgres -d smart_estate -c "\dt"
```

## 5. 初始化机制

当前项目数据库初始化分两层：

### 第一层：数据库容器初始化

数据库容器第一次创建时会执行 [docker/init-db.sql](docker/init-db.sql)，主要负责：

1. 创建 `postgis`
2. 创建 `vector`
3. 创建 `uuid-ossp`
4. 尝试写入部分初始化数据

### 第二层：后端启动自动建表

业务表主要依赖后端启动时自动创建：

```bash
docker compose up -d backend
```

或本地启动后端：

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

说明：

- 当 `DEBUG=true` 时，后端会自动建库、建扩展、建表并写入示例数据。
- 所以只启动数据库容器并不代表业务表一定已经生成。

## 6. 重置数据库

### 停止数据库容器

```bash
docker compose stop postgres
```

### 删除数据库容器

```bash
docker compose rm -f postgres
```

### 连同数据卷一起删除

```bash
docker compose down -v
```

说明：

- 这会删除 `pgdata` 卷。
- 删除后再次启动数据库，会重新执行初始化 SQL。

### 重建数据库完整流程

```bash
docker compose down -v
docker compose up -d postgres redis
docker compose up -d backend
```

## 7. 导出当前数据库

### 使用项目内脚本导出

Windows 下可直接双击：

- [导出当前数据库初始化文件.cmd](导出当前数据库初始化文件.cmd)

会生成两份文件：

- [docker/current-db.full.sql](docker/current-db.full.sql)
- [docker/current-db.data.sql](docker/current-db.data.sql)

### 手工导出完整快照

```bash
docker exec smartestate-db sh -c "pg_dump -U postgres -d smart_estate --clean --if-exists --no-owner --no-privileges --encoding=UTF8 > /tmp/current-db.full.sql"
docker cp smartestate-db:/tmp/current-db.full.sql ./docker/current-db.full.sql
docker exec smartestate-db sh -c "rm -f /tmp/current-db.full.sql"
```

### 手工导出仅数据 SQL

```bash
docker exec smartestate-db sh -c "pg_dump -U postgres -d smart_estate --data-only --column-inserts --inserts --disable-triggers --no-owner --no-privileges --encoding=UTF8 > /tmp/current-db.data.sql"
docker cp smartestate-db:/tmp/current-db.data.sql ./docker/current-db.data.sql
docker exec smartestate-db sh -c "rm -f /tmp/current-db.data.sql"
```

## 8. 导入初始化文件

### 导入完整快照

```bash
docker exec -i smartestate-db psql -U postgres -d smart_estate < ./docker/current-db.full.sql
```

### 导入数据初始化文件

```bash
docker exec -i smartestate-db psql -U postgres -d smart_estate < ./docker/current-db.data.sql
```

说明：

- 导入前建议确认目标库表结构已存在。
- `current-db.data.sql` 更适合回灌演示数据。
- `current-db.full.sql` 更适合整库恢复。

## 9. 常用排查命令

### 查看用户数据

```bash
docker exec smartestate-db psql -U postgres -d smart_estate -c "SELECT username, role, is_active, is_approved FROM users ORDER BY username;"
```

### 查看扩展是否安装成功

```bash
docker exec smartestate-db psql -U postgres -d smart_estate -c "SELECT * FROM pg_extension;"
```

### 查看数据库大小

```bash
docker exec smartestate-db psql -U postgres -d smart_estate -c "SELECT pg_size_pretty(pg_database_size('smart_estate'));"
```

## 10. 推荐使用顺序

如果你只是要把数据库部署起来并配合当前项目使用，建议按这个顺序：

```bash
docker compose up -d postgres redis
docker compose up -d backend
docker compose logs -f postgres
```

然后访问：

- 数据库宿主机端口：`127.0.0.1:5434`
- 后端健康检查：`http://localhost:8000/health`

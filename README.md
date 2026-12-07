# DEMO机台管理系统

研发 DEMO 机台（原理机）的配置与变更信息化管理系统。

- 后端：FastAPI + SQLAlchemy 2.0 + SQLite（`DATABASE_URL` 可切换 MySQL，Alembic 迁移）
- 前端：Vue 3 + Vite + vue-router（hash 路由）
- 文档：`docs/需求文档.md`、`docs/设计文档.md`（**每次改代码必须同步更新**）
- 回归：`backend/tests/`（**每次迭代必须全部通过**）

## 快速启动

```bash
# 1. 后端（首次启动自动建表+种子数据，生成 demo_machine.db）
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload          # http://127.0.0.1:8000  API 文档 /docs

# 2. 前端（开发模式，代理 /api 到 8000）
cd frontend
npm install
npm run dev                            # http://127.0.0.1:5173

# 生产模式：前端构建后由 FastAPI 同源托管
cd frontend && npm run build
cd ../backend && uvicorn app.main:app  # http://127.0.0.1:8000
```

## 回归测试

```bash
cd backend && pytest -q
```

## 切换 MySQL

```bash
pip install pymysql
export DATABASE_URL="mysql+pymysql://user:pass@host:3306/demo_machine?charset=utf8mb4"
cd backend && alembic revision --autogenerate -m "init" && alembic upgrade head
```

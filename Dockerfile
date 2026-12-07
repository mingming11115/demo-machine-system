# DEMO机台管理系统 · 一体化部署镜像
# 阶段1：构建前端
FROM node:20-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# 阶段2：后端运行时（FastAPI 同源托管前端产物）
FROM python:3.12-slim
WORKDIR /srv
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir fastapi "uvicorn[standard]" sqlalchemy alembic
COPY backend/ ./
COPY --from=frontend /build/dist ./frontend/dist
ENV PORT=8000
EXPOSE 8000
# 启动即自动建表 + 种子数据（SQLite 文件在容器内 /srv/demo_machine.db）
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]

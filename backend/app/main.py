"""FastAPI 入口：API 路由 + 生产模式下托管前端构建产物。"""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routers import changes, dashboard, machines, materials, settings
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.environ.get("DMS_SKIP_STARTUP_SEED"):  # 测试环境由 fixture 建库
        Base.metadata.create_all(engine)
        seed()
    yield


app = FastAPI(title="DEMO机台管理系统 API", version="1.0.0", lifespan=lifespan)

# 开发模式 vite dev server 跨域；生产同源托管，CORS 不影响
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(machines.router)
app.include_router(materials.router)
app.include_router(changes.router)
app.include_router(settings.router)
app.include_router(dashboard.router)

FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"


@app.get("/api/health")
def health():
    return {"status": "ok"}


# 生产模式：托管前端构建产物（存在 dist 时生效，hash 路由由前端处理）
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        return FileResponse(FRONTEND_DIST / "index.html")

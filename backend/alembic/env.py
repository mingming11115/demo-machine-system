"""Alembic 环境：元数据来自 app.models，URL 取 DATABASE_URL（默认 SQLite）。

切换 MySQL：DATABASE_URL=mysql+pymysql://user:pass@host/db?charset=utf8mb4 alembic upgrade head
"""
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app.database import Base
from app import models  # noqa: F401  确保所有模型已注册到 metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
url = os.environ.get("DATABASE_URL", "sqlite:///./demo_machine.db")


def run_migrations_offline() -> None:
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True,
                      dialect_opts={"paramstyle": "named"}, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    connectable = create_engine(url, connect_args=connect_args)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata,
                          render_as_batch=True)  # batch 模式兼容 SQLite 的 ALTER 限制
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

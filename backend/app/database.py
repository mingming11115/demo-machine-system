"""数据库连接：默认 SQLite，通过 DATABASE_URL 环境变量可切换 MySQL。

SQLite -> MySQL：仅需设置
    DATABASE_URL=mysql+pymysql://user:pass@host:3306/demo_machine?charset=utf8mb4
然后执行 alembic upgrade head。全部数据访问走 ORM，无方言 SQL。
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./demo_machine.db")

# SQLite 需要 check_same_thread=False；MySQL 不支持该参数，按需传参
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

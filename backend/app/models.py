"""SQLAlchemy ORM 模型。所有类型均为 SQLite/MySQL 兼容。"""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

MACHINE_STATUSES = ("在研", "联调中", "试运行", "已转产", "停用")
CHANGE_TYPES = ("物料替换", "软件升级", "BOM 结构变更", "文档参数变更")
CHANGE_STATUSES = ("草稿", "审批中", "待实施", "已实施", "已驳回")
NODE_STATES = ("todo", "current", "done", "rejected")


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)  # DEMO-XXX
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    project: Mapped[str] = mapped_column(String(100), nullable=False)
    owner: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="在研")
    location: Mapped[str] = mapped_column(String(100), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    created: Mapped[str] = mapped_column(String(10), nullable=False)  # ISO 日期

    bom_items: Mapped[list["BomItem"]] = relationship(cascade="all, delete-orphan")
    software: Mapped[list["SoftwareVersion"]] = relationship(cascade="all, delete-orphan")
    changes: Mapped[list["Change"]] = relationship(back_populates="machine")


class BomItem(Base):
    __tablename__ = "bom_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machines.id"), index=True)
    group_name: Mapped[str] = mapped_column(String(50), nullable=False)
    pn: Mapped[str] = mapped_column(String(20), nullable=False)  # 逻辑关联 materials.pn
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    spec: Mapped[str] = mapped_column(String(200), default="")
    vendor: Mapped[str] = mapped_column(String(50), default="")
    qty: Mapped[int] = mapped_column(Integer, default=1)
    is_key: Mapped[bool] = mapped_column(Boolean, default=False)
    rev: Mapped[str] = mapped_column(String(4), default="A")


class SoftwareVersion(Base):
    __tablename__ = "software_versions"
    __table_args__ = (UniqueConstraint("machine_id", "name", name="uq_sw_machine_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machines.id"), index=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    type: Mapped[str] = mapped_column(String(10), nullable=False)  # 软件/PLC/固件/配方
    version: Mapped[str] = mapped_column(String(30), nullable=False)
    updated: Mapped[str] = mapped_column(String(10), default="")
    owner: Mapped[str] = mapped_column(String(50), default="")
    note: Mapped[str] = mapped_column(String(200), default="")


class Material(Base):
    __tablename__ = "materials"

    pn: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cat: Mapped[str] = mapped_column(String(20), nullable=False)
    spec: Mapped[str] = mapped_column(String(200), default="")
    vendor: Mapped[str] = mapped_column(String(50), default="")
    status: Mapped[str] = mapped_column(String(10), default="在库")  # 在库/装机/缺货
    stock: Mapped[int] = mapped_column(Integer, default=0)


class Change(Base):
    __tablename__ = "changes"

    no: Mapped[str] = mapped_column(String(20), primary_key=True)  # ECR-YYYY-NNN
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    machine_id: Mapped[str] = mapped_column(ForeignKey("machines.id"), index=True)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="")
    # {"items": [{pn,name,before,after}], "sw": {name,before,after} | None}
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="草稿")
    applicant: Mapped[str] = mapped_column(String(50), nullable=False)
    created: Mapped[str] = mapped_column(String(10), nullable=False)
    planned_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    actual_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    impl_result: Mapped[str | None] = mapped_column(Text, nullable=True)

    machine: Mapped[Machine] = relationship(back_populates="changes")
    nodes: Mapped[list["ChangeNode"]] = relationship(
        cascade="all, delete-orphan", order_by="ChangeNode.seq"
    )


class ChangeNode(Base):
    __tablename__ = "change_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    change_no: Mapped[str] = mapped_column(ForeignKey("changes.no"), index=True)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    node: Mapped[str] = mapped_column(String(50), nullable=False)
    assignee: Mapped[str] = mapped_column(String(50), default="待分配")
    state: Mapped[str] = mapped_column(String(10), default="todo")
    time: Mapped[str] = mapped_column(String(16), default="")
    comment: Mapped[str] = mapped_column(Text, default="")


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(200), default="")
    users: Mapped[int] = mapped_column(Integer, default=0)


class RolePerm(Base):
    __tablename__ = "role_perms"
    __table_args__ = (UniqueConstraint("role_id", "module", name="uq_role_module"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("roles.id"), index=True)
    module: Mapped[str] = mapped_column(String(50), nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=0)  # 0 无 / 1 只读 / 2 可操作


class FlowTemplate(Base):
    __tablename__ = "flow_templates"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    scope: Mapped[str] = mapped_column(String(100), default="")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    nodes: Mapped[list] = mapped_column(JSON, default=list)  # ["发起申请", ...]

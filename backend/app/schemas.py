"""Pydantic 请求/响应模型。"""
from typing import Optional

from pydantic import BaseModel, Field


# ---------- 机台 ----------
class MachineCreate(BaseModel):
    id: str = Field(pattern=r"^DEMO-\d{3}$", description="格式 DEMO-XXX")
    name: str = Field(min_length=1)
    project: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    status: str = "在研"
    location: str = ""
    description: str = ""


class MachineUpdate(BaseModel):
    name: Optional[str] = None
    project: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None


# ---------- 物料 ----------
class MaterialCreate(BaseModel):
    pn: str = Field(min_length=1)
    name: str = Field(min_length=1)
    cat: str = Field(min_length=1)
    spec: str = ""
    vendor: str = ""
    stock: int = Field(default=0, ge=0)


# ---------- 变更 ----------
class ChangeItem(BaseModel):
    pn: str
    name: str = ""
    before: str = ""
    after: str = Field(min_length=1)


class ChangeSw(BaseModel):
    name: str
    before: str = ""
    after: str = Field(min_length=1)


class ChangeCreate(BaseModel):
    title: str = Field(min_length=1)
    machine_id: str
    type: str
    reason: str = Field(min_length=1)
    applicant: str = "周明远"
    items: list[ChangeItem] = []
    sw: Optional[ChangeSw] = None
    submit: bool = True  # True 直接进审批；False 存草稿


class ActionComment(BaseModel):
    comment: str = ""


class RejectBody(BaseModel):
    comment: str = Field(min_length=1, description="驳回必须填写意见")


class ImplementBody(BaseModel):
    result: str = Field(min_length=1, description="实施结果与验证情况")


# ---------- 设置 ----------
class PermUpdate(BaseModel):
    role_id: str
    module: str
    level: int = Field(ge=0, le=2)


class FlowNodeAdd(BaseModel):
    name: str = Field(min_length=1)


class FlowToggle(BaseModel):
    enabled: bool

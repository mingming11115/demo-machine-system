"""研发变更：发起 / 审批 / 驳回 / 实施确认 / 草稿提交。

状态机规则（见设计文档第 5 节）：
R1 审批到达末节点（实施后验证确认）即转「待实施」；
R2 实施确认 → 「已实施」并同步机台配置基线；
R3 驳回必填意见，单据终态；
R4 草稿提交时按流程模板实例化节点。
"""
import datetime
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    BomItem, Change, CHANGE_TYPES, ChangeNode, FlowTemplate, Machine, SoftwareVersion,
)
from ..schemas import ActionComment, ChangeCreate, ImplementBody, RejectBody

router = APIRouter(prefix="/api/changes", tags=["changes"])


def _today() -> str:
    return datetime.date.today().isoformat()


def _now() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def _next_no(db: Session) -> str:
    year = datetime.date.today().year
    prefix = f"ECR-{year}-"
    seqs = [int(m.group(1)) for c in db.query(Change.no).all()
            if (m := re.fullmatch(rf"ECR-{year}-(\d+)", c[0] or ""))]
    return f"{prefix}{(max(seqs) if seqs else 0) + 1:03d}"


def _flow_for(change_type: str, db: Session) -> FlowTemplate:
    fid = "sw" if change_type == "软件升级" else "std"
    tpl = db.get(FlowTemplate, fid)
    if not tpl or not tpl.enabled:
        tpl = db.query(FlowTemplate).filter(FlowTemplate.enabled.is_(True)).first()
    if not tpl:
        raise HTTPException(422, "没有可用的审批流程模板，请先在系统设置中启用")
    return tpl


def change_dict(c: Change) -> dict:
    current = next((n for n in c.nodes if n.state == "current"), None)
    return {
        "no": c.no, "title": c.title, "machine": c.machine_id, "type": c.type,
        "reason": c.reason, "items": (c.payload or {}).get("items", []),
        "sw": (c.payload or {}).get("sw"), "status": c.status,
        "applicant": c.applicant, "created": c.created,
        "current_node": current.node if current else None,
        "flow": [{"node": n.node, "by": n.assignee, "state": n.state,
                  "time": n.time, "comment": n.comment} for n in c.nodes],
        "implemented": None if c.planned_date is None else {
            "planned": c.planned_date, "actual": c.actual_date, "result": c.impl_result,
        },
    }


@router.get("")
def list_changes(q: str = "", status: str = "全部", db: Session = Depends(get_db)):
    qry = db.query(Change)
    if status and status != "全部":
        qry = qry.filter(Change.status == status)
    if q:
        like = f"%{q}%"
        qry = qry.filter(Change.no.like(like) | Change.title.like(like) | Change.machine_id.like(like))
    rows = qry.order_by(Change.created.desc(), Change.no.desc()).all()
    return {"items": [change_dict(c) for c in rows], "total": len(rows)}


@router.post("", status_code=201)
def create_change(body: ChangeCreate, db: Session = Depends(get_db)):
    if body.type not in CHANGE_TYPES:
        raise HTTPException(422, f"非法变更类型：{body.type}")
    if not db.get(Machine, body.machine_id):
        raise HTTPException(404, f"未找到机台 {body.machine_id}")
    if body.type == "软件升级" and not body.sw:
        raise HTTPException(422, "软件升级必须指定变更对象（软件/PLC/固件）")
    if body.type != "软件升级" and not body.items:
        raise HTTPException(422, "物料类变更必须指定变更物料")

    tpl = _flow_for(body.type, db)
    c = Change(no=_next_no(db), title=body.title, machine_id=body.machine_id,
               type=body.type, reason=body.reason,
               payload={"items": [i.model_dump() for i in body.items],
                        "sw": body.sw.model_dump() if body.sw else None},
               status="审批中" if body.submit else "草稿",
               applicant=body.applicant, created=_today())
    for i, node_name in enumerate(tpl.nodes):
        if not body.submit:
            state = "todo"
        elif i == 0:
            state = "done"
        elif i == 1:
            state = "current"
        else:
            state = "todo"
        c.nodes.append(ChangeNode(seq=i, node=node_name,
                                  assignee=body.applicant if i == 0 else "待分配",
                                  state=state, time=_now() if (body.submit and i == 0) else ""))
    db.add(c)
    db.commit()
    return change_dict(c)


@router.get("/{no}")
def get_change(no: str, db: Session = Depends(get_db)):
    c = db.get(Change, no)
    if not c:
        raise HTTPException(404, f"未找到变更单 {no}")
    return change_dict(c)


@router.post("/{no}/submit")
def submit_draft(no: str, db: Session = Depends(get_db)):
    c = db.get(Change, no)
    if not c:
        raise HTTPException(404, f"未找到变更单 {no}")
    if c.status != "草稿":
        raise HTTPException(422, f"仅草稿可提交，当前状态：{c.status}")
    if not c.nodes:
        raise HTTPException(422, "变更单缺少审批节点，数据异常")
    c.nodes[0].state, c.nodes[0].time = "done", _now()
    if len(c.nodes) > 1:
        c.nodes[1].state = "current"
    else:  # 单节点流程：提交即待实施（R1）
        c.status = "待实施"
        c.planned_date = _today()
        db.commit()
        return change_dict(c)
    c.status = "审批中"
    db.commit()
    return change_dict(c)


@router.post("/{no}/approve")
def approve(no: str, body: ActionComment, db: Session = Depends(get_db)):
    c = db.get(Change, no)
    if not c:
        raise HTTPException(404, f"未找到变更单 {no}")
    if c.status != "审批中":
        raise HTTPException(422, f"仅审批中的单据可审批，当前状态：{c.status}")
    cur = next((n for n in c.nodes if n.state == "current"), None)
    if not cur:
        raise HTTPException(422, "变更单缺少当前审批节点，数据异常")
    cur.state, cur.time = "done", _now()
    cur.comment = body.comment or "同意。"

    nxt = next((n for n in c.nodes if n.state == "todo"), None)
    if nxt is None or nxt.seq == len(c.nodes) - 1:
        # R1：到达末节点（实施后验证确认）→ 待实施
        if nxt is not None:
            nxt.state = "current"
        c.status = "待实施"
        c.planned_date = c.planned_date or _today()
    else:
        nxt.state = "current"
    db.commit()
    return change_dict(c)


@router.post("/{no}/reject")
def reject(no: str, body: RejectBody, db: Session = Depends(get_db)):
    c = db.get(Change, no)
    if not c:
        raise HTTPException(404, f"未找到变更单 {no}")
    if c.status != "审批中":
        raise HTTPException(422, f"仅审批中的单据可驳回，当前状态：{c.status}")
    cur = next((n for n in c.nodes if n.state == "current"), None)
    if not cur:
        raise HTTPException(422, "变更单缺少当前审批节点，数据异常")
    cur.state, cur.time, cur.comment = "rejected", _now(), body.comment
    c.status = "已驳回"
    db.commit()
    return change_dict(c)


def _bump_rev(rev: str) -> str:
    return chr(ord(rev[-1]) + 1) if rev and rev[-1] < "Z" else rev


def _sync_config(c: Change, db: Session) -> None:
    """R2：实施完成后同步机台配置基线。"""
    payload = c.payload or {}
    for item in payload.get("items", []):
        row = (db.query(BomItem)
               .filter(BomItem.machine_id == c.machine_id, BomItem.pn == item["pn"])
               .first())
        if row:
            row.spec = (item.get("after") or "").split(" / ")[0] or row.spec
            row.rev = _bump_rev(row.rev)
    sw = payload.get("sw")
    if sw:
        row = (db.query(SoftwareVersion)
               .filter(SoftwareVersion.machine_id == c.machine_id,
                       SoftwareVersion.name == sw["name"]).first())
        if row:
            row.version = sw["after"]
            row.updated = _today()
            row.note = f"变更单 {c.no}"


@router.post("/{no}/implement")
def implement(no: str, body: ImplementBody, db: Session = Depends(get_db)):
    c = db.get(Change, no)
    if not c:
        raise HTTPException(404, f"未找到变更单 {no}")
    if c.status != "待实施":
        raise HTTPException(422, f"仅待实施的单据可确认实施，当前状态：{c.status}")
    c.actual_date = _today()
    c.impl_result = body.result
    cur = next((n for n in c.nodes if n.state == "current"), None)
    if cur:
        cur.state, cur.time = "done", _now()
        cur.comment = f"实施完成：{body.result}"
    c.status = "已实施"
    _sync_config(c, db)
    db.commit()
    return change_dict(c)

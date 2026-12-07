"""系统设置：角色 / 权限矩阵 / 审批流程模板。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import FlowTemplate, Role, RolePerm
from ..schemas import FlowNodeAdd, FlowToggle, PermUpdate
from ..seed import PERM_MODULES

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/roles")
def list_roles(db: Session = Depends(get_db)):
    roles = db.query(Role).order_by(Role.id).all()
    perms = db.query(RolePerm).all()
    perm_map = {}
    for p in perms:
        perm_map.setdefault(p.role_id, {})[p.module] = p.level
    return {
        "modules": PERM_MODULES,
        "roles": [{"id": r.id, "name": r.name, "desc": r.description, "users": r.users,
                   "perms": [perm_map.get(r.id, {}).get(m, 0) for m in PERM_MODULES]}
                  for r in roles],
    }


@router.put("/perms")
def update_perm(body: PermUpdate, db: Session = Depends(get_db)):
    if body.module not in PERM_MODULES:
        raise HTTPException(422, f"未知功能模块：{body.module}")
    if not db.get(Role, body.role_id):
        raise HTTPException(404, f"未找到角色 {body.role_id}")
    row = (db.query(RolePerm)
           .filter(RolePerm.role_id == body.role_id, RolePerm.module == body.module)
           .first())
    if row:
        row.level = body.level
    else:
        db.add(RolePerm(role_id=body.role_id, module=body.module, level=body.level))
    db.commit()
    return {"role_id": body.role_id, "module": body.module, "level": body.level}


@router.get("/flows")
def list_flows(db: Session = Depends(get_db)):
    rows = db.query(FlowTemplate).order_by(FlowTemplate.id).all()
    return {"items": [{"id": f.id, "name": f.name, "scope": f.scope,
                       "enabled": f.enabled, "nodes": f.nodes} for f in rows]}


@router.post("/flows/{fid}/toggle")
def toggle_flow(fid: str, body: FlowToggle, db: Session = Depends(get_db)):
    f = db.get(FlowTemplate, fid)
    if not f:
        raise HTTPException(404, f"未找到流程模板 {fid}")
    f.enabled = body.enabled
    db.commit()
    return {"id": f.id, "enabled": f.enabled}


@router.post("/flows/{fid}/nodes", status_code=201)
def add_flow_node(fid: str, body: FlowNodeAdd, db: Session = Depends(get_db)):
    f = db.get(FlowTemplate, fid)
    if not f:
        raise HTTPException(404, f"未找到流程模板 {fid}")
    nodes = list(f.nodes)
    nodes.insert(max(len(nodes) - 1, 1), body.name)  # 插入到末节点之前
    f.nodes = nodes
    db.commit()
    return {"id": f.id, "nodes": f.nodes}


@router.delete("/flows/{fid}/nodes/{idx}")
def del_flow_node(fid: str, idx: int, db: Session = Depends(get_db)):
    f = db.get(FlowTemplate, fid)
    if not f:
        raise HTTPException(404, f"未找到流程模板 {fid}")
    nodes = list(f.nodes)
    if idx <= 0 or idx >= len(nodes) - 1:
        raise HTTPException(422, "首末节点不可删除")
    nodes.pop(idx)
    f.nodes = nodes
    db.commit()
    return {"id": f.id, "nodes": f.nodes}

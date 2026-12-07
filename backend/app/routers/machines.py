"""机台：列表 / 建档 / 详情 / 编辑 / 配置基线 / 机台变更记录。"""
import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BomItem, Change, Machine, MACHINE_STATUSES, SoftwareVersion
from ..schemas import MachineCreate, MachineUpdate

router = APIRouter(prefix="/api/machines", tags=["machines"])


def machine_dict(m: Machine) -> dict:
    return {
        "id": m.id, "name": m.name, "project": m.project, "owner": m.owner,
        "status": m.status, "location": m.location, "desc": m.description,
        "created": m.created,
    }


@router.get("")
def list_machines(q: str = "", status: str = "全部", db: Session = Depends(get_db)):
    qry = db.query(Machine)
    if status and status != "全部":
        qry = qry.filter(Machine.status == status)
    if q:
        like = f"%{q}%"
        qry = qry.filter(Machine.id.like(like) | Machine.name.like(like) | Machine.owner.like(like))
    rows = qry.order_by(Machine.id).all()
    return {"items": [machine_dict(m) for m in rows], "total": len(rows)}


@router.post("", status_code=201)
def create_machine(body: MachineCreate, db: Session = Depends(get_db)):
    if body.status not in MACHINE_STATUSES:
        raise HTTPException(422, f"非法状态：{body.status}")
    if db.get(Machine, body.id):
        raise HTTPException(422, f"机台编号 {body.id} 已存在")
    m = Machine(id=body.id, name=body.name, project=body.project, owner=body.owner,
                status=body.status, location=body.location, description=body.description,
                created=datetime.date.today().isoformat())
    db.add(m)
    db.commit()
    return machine_dict(m)


@router.get("/{mid}")
def get_machine(mid: str, db: Session = Depends(get_db)):
    m = db.get(Machine, mid)
    if not m:
        raise HTTPException(404, f"未找到机台 {mid}")
    d = machine_dict(m)
    d["key_count"] = sum(1 for b in m.bom_items if b.is_key)
    d["change_count"] = len(m.changes)
    return d


@router.put("/{mid}")
def update_machine(mid: str, body: MachineUpdate, db: Session = Depends(get_db)):
    m = db.get(Machine, mid)
    if not m:
        raise HTTPException(404, f"未找到机台 {mid}")
    data = body.model_dump(exclude_none=True)
    if "status" in data and data["status"] not in MACHINE_STATUSES:
        raise HTTPException(422, f"非法状态：{data['status']}")
    for k, v in data.items():
        setattr(m, "description" if k == "description" else k, v)
    db.commit()
    return machine_dict(m)


@router.get("/{mid}/config")
def get_config(mid: str, db: Session = Depends(get_db)):
    m = db.get(Machine, mid)
    if not m:
        raise HTTPException(404, f"未找到机台 {mid}")
    groups: dict[str, list] = {}
    for b in m.bom_items:
        groups.setdefault(b.group_name, []).append({
            "pn": b.pn, "name": b.name, "spec": b.spec, "vendor": b.vendor,
            "qty": b.qty, "key": b.is_key, "rev": b.rev,
        })
    bom = [{"group": g, "items": items} for g, items in groups.items()]
    software = [{
        "name": s.name, "type": s.type, "ver": s.version,
        "updated": s.updated, "owner": s.owner, "note": s.note,
    } for s in m.software]
    return {"bom": bom, "software": software}


@router.get("/{mid}/changes")
def machine_changes(mid: str, db: Session = Depends(get_db)):
    if not db.get(Machine, mid):
        raise HTTPException(404, f"未找到机台 {mid}")
    rows = (db.query(Change).filter(Change.machine_id == mid)
            .order_by(Change.created.desc()).all())
    return {"items": [{
        "no": c.no, "title": c.title, "type": c.type, "applicant": c.applicant,
        "created": c.created, "status": c.status,
    } for c in rows]}

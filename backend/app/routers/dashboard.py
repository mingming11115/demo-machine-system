"""工作台聚合数据。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Change, Machine, Material

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(db: Session = Depends(get_db)):
    machines = db.query(Machine).all()
    changes = db.query(Change).order_by(Change.created.desc(), Change.no.desc()).all()

    def brief(c: Change) -> dict:
        return {"no": c.no, "title": c.title, "machine": c.machine_id, "type": c.type,
                "status": c.status, "applicant": c.applicant, "created": c.created,
                "planned": c.planned_date}

    return {
        "machine_total": len(machines),
        "machine_by_status": {s: sum(1 for m in machines if m.status == s)
                              for s in ("在研", "联调中", "试运行", "已转产", "停用")},
        "pending_approval": sum(1 for c in changes if c.status == "审批中"),
        "pending_implement": sum(1 for c in changes if c.status == "待实施"),
        "material_total": db.query(Material).count(),
        "recent_changes": [brief(c) for c in changes[:5]],
        "todo_approvals": [brief(c) for c in changes if c.status == "审批中"],
        "todo_implement": [brief(c) for c in changes if c.status == "待实施"],
    }

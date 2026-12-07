"""研发物料库：分类树 / 列表 / 新增 / 详情反查。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BomItem, Change, Material
from ..schemas import MaterialCreate

router = APIRouter(prefix="/api/materials", tags=["materials"])

ALL_CAT = "全部"


def material_dict(db: Session, m: Material) -> dict:
    machines = db.query(BomItem.machine_id).filter(BomItem.pn == m.pn).distinct().count()
    return {
        "pn": m.pn, "name": m.name, "cat": m.cat, "spec": m.spec,
        "vendor": m.vendor, "status": m.status, "stock": m.stock, "machines": machines,
    }


@router.get("/categories")
def categories(db: Session = Depends(get_db)):
    rows = db.query(Material.cat).distinct().all()
    cats = [r[0] for r in rows]
    return {"items": [ALL_CAT] + cats,
            "counts": {ALL_CAT: db.query(Material).count(),
                       **{c: db.query(Material).filter(Material.cat == c).count() for c in cats}}}


@router.get("")
def list_materials(q: str = "", cat: str = ALL_CAT, db: Session = Depends(get_db)):
    qry = db.query(Material)
    if cat and cat != ALL_CAT:
        qry = qry.filter(Material.cat == cat)
    if q:
        like = f"%{q}%"
        qry = qry.filter(Material.pn.like(like) | Material.name.like(like) | Material.spec.like(like))
    rows = qry.order_by(Material.pn).all()
    return {"items": [material_dict(db, m) for m in rows], "total": len(rows)}


@router.post("", status_code=201)
def create_material(body: MaterialCreate, db: Session = Depends(get_db)):
    if db.get(Material, body.pn):
        raise HTTPException(422, f"料号 {body.pn} 已存在")
    status = "在库" if body.stock > 0 else "缺货"
    m = Material(pn=body.pn, name=body.name, cat=body.cat, spec=body.spec,
                 vendor=body.vendor, status=status, stock=body.stock)
    db.add(m)
    db.commit()
    return material_dict(db, m)


@router.get("/{pn}")
def material_detail(pn: str, db: Session = Depends(get_db)):
    m = db.get(Material, pn)
    if not m:
        raise HTTPException(404, f"未找到物料 {pn}")
    used = (db.query(BomItem).filter(BomItem.pn == pn).all())
    used_by = [{"machine_id": b.machine_id, "group": b.group_name} for b in used]
    # 相关变更：payload JSON 文本匹配料号（迭代1简化实现，方言无关）
    related = [c for c in db.query(Change).all()
               if any(i.get("pn") == pn for i in (c.payload or {}).get("items", []))]
    return {
        **material_dict(db, m),
        "used_by": used_by,
        "changes": [{"no": c.no, "title": c.title, "status": c.status, "created": c.created}
                    for c in related],
    }

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.deps import get_db, require_role
from app.models import Section
from app.schemas import SectionCreate, SectionUpdate, SectionOut
from app.services.pagination import paginate

router = APIRouter(prefix="/sections", tags=["sections"])

@router.get("/", response_model=List[SectionOut])
def list_sections(q: Optional[str] = None, page: int = 1, size: int = 10, db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    query = db.query(Section)
    if q:
        like = f"%{q}%"
        query = query.filter(Section.name.ilike(like))
    offset, limit = paginate(page, size)
    items = query.order_by(Section.name.asc()).offset(offset).limit(limit).all()
    return items

@router.post("/", response_model=SectionOut)
def create_section(payload: SectionCreate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    exists = db.query(Section).filter(Section.name == payload.name).first()
    if exists:
        raise HTTPException(400, "name already exists")
    obj = Section(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.put("/{section_id}", response_model=SectionOut)
def update_section(section_id: int, payload: SectionUpdate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Section, section_id)
    if not obj:
        raise HTTPException(404, "Section not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit(); db.refresh(obj)
    return obj

@router.delete("/{section_id}")
def delete_section(section_id: int, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Section, section_id)
    if not obj:
        raise HTTPException(404, "Section not found")
    db.delete(obj); db.commit()
    return {"ok": True}

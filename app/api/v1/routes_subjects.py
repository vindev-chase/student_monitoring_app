from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.deps import get_db, require_role
from app.models import Subject
from app.schemas import SubjectCreate, SubjectUpdate, SubjectOut
from app.services.pagination import paginate

router = APIRouter(prefix="/subjects", tags=["subjects"])

@router.get("/", response_model=List[SubjectOut])
def list_subjects(q: Optional[str] = None, page: int = 1, size: int = 10, db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    query = db.query(Subject)
    if q:
        like = f"%{q}%"
        query = query.filter((Subject.name.ilike(like)) | (Subject.code.ilike(like)))
    offset, limit = paginate(page, size)
    items = query.order_by(Subject.code.asc()).offset(offset).limit(limit).all()
    return items

@router.post("/", response_model=SubjectOut)
def create_subject(payload: SubjectCreate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    exists = db.query(Subject).filter(Subject.code == payload.code).first()
    if exists:
        raise HTTPException(400, "code already exists")
    obj = Subject(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.put("/{subject_id}", response_model=SubjectOut)
def update_subject(subject_id: int, payload: SubjectUpdate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Subject, subject_id)
    if not obj:
        raise HTTPException(404, "Subject not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit(); db.refresh(obj)
    return obj

@router.delete("/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Subject, subject_id)
    if not obj:
        raise HTTPException(404, "Subject not found")
    db.delete(obj); db.commit()
    return {"ok": True}

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.deps import get_db, require_role
from app.models import Student
from app.schemas import StudentCreate, StudentUpdate, StudentOut
from app.services.pagination import paginate

router = APIRouter(prefix="/students", tags=["students"])

@router.get("/", response_model=List[StudentOut])
def list_students(
    q: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _=Depends(require_role("admin", "staff", "viewer"))
):
    query = db.query(Student)
    if q:
        like = f"%{q}%"
        query = query.filter((Student.name.ilike(like)) | (Student.email.ilike(like)) | (Student.student_id.ilike(like)))
    offset, limit = paginate(page, size)
    items = query.order_by(Student.created_at.desc()).offset(offset).limit(limit).all()
    return items

@router.post("/", response_model=StudentOut)
def create_student(student: StudentCreate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    exists = db.query(Student).filter(Student.student_id == student.student_id).first()
    if exists:
        raise HTTPException(400, "student_id already exists")
    obj = Student(**student.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    obj = db.get(Student, student_id)
    if not obj:
        raise HTTPException(404, "Student not found")
    return obj

@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Student, student_id)
    if not obj:
        raise HTTPException(404, "Student not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit(); db.refresh(obj)
    return obj

@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db), _=Depends(require_role("admin","staff"))):
    obj = db.get(Student, student_id)
    if not obj:
        raise HTTPException(404, "Student not found")
    db.delete(obj); db.commit()
    return {"ok": True}

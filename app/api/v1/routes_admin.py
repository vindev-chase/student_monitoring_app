import io, csv
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db, require_role
from app.models import Student, Subject, Section

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/import/students")
def import_students(file: UploadFile = File(...), db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV accepted")
    data = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(data))
    inserted = 0
    for row in reader:
        student_id = row.get("student_id")
        name = row.get("name")
        email = row.get("email")
        phone = row.get("phone")
        if not student_id or not name:
            continue
        exists = db.query(Student).filter(Student.student_id == student_id).first()
        if exists:
            continue
        obj = Student(student_id=student_id, name=name, email=email, phone=phone)
        db.add(obj); inserted += 1
    db.commit()
    return {"inserted": inserted}

@router.post("/import/subjects")
def import_subjects(file: UploadFile = File(...), db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV accepted")
    data = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(data))
    inserted = 0
    for row in reader:
        code = row.get("code")
        name = row.get("name")
        units = int(row.get("units") or 0)
        if not code or not name:
            continue
        exists = db.query(Subject).filter(Subject.code == code).first()
        if exists:
            continue
        obj = Subject(code=code, name=name, units=units)
        db.add(obj); inserted += 1
    db.commit()
    return {"inserted": inserted}

@router.post("/import/sections")
def import_sections(file: UploadFile = File(...), db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV accepted")
    data = file.file.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(data))
    inserted = 0
    for row in reader:
        name = row.get("name")
        if not name:
            continue
        exists = db.query(Section).filter(Section.name == name).first()
        if exists:
            continue
        obj = Section(name=name)
        db.add(obj); inserted += 1
    db.commit()
    return {"inserted": inserted}

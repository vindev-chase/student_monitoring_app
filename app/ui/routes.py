from fastapi import APIRouter, Depends, Request, Form, HTTPException, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.deps import get_db, get_current_user, require_role
from app.auth.hashing import verify_password, get_password_hash
from app.auth.jwt import create_access_token
from app.models import User, Student, Subject, Section
from app.services.pagination import paginate

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    student_count = db.query(Student).count()
    subject_count = db.query(Subject).count()
    section_count = db.query(Section).count()
    return request.app.state.templates.TemplateResponse("dashboard.html", {"request": request, "user": user,
        "student_count": student_count, "subject_count": subject_count, "section_count": section_count})

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return request.app.state.templates.TemplateResponse("auth/login.html", {"request": request})

@router.post("/login")
def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(400, "Invalid credentials")
    token = create_access_token(subject=user.email)
    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie("access_token", f"Bearer {token}", httponly=True, samesite="lax")
    return resp

@router.post("/logout")
def logout():
    resp = RedirectResponse(url="/login", status_code=303)
    resp.delete_cookie("access_token")
    return resp

@router.get("/students", response_class=HTMLResponse)
def students_page(request: Request, q: Optional[str] = None, page: int = 1, size: int = 10,
                  db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    query = db.query(Student)
    if q:
        like = f"%{q}%"
        query = query.filter((Student.name.ilike(like)) | (Student.email.ilike(like)) | (Student.student_id.ilike(like)))
    total = query.count()
    offset, limit = paginate(page, size)
    items = query.order_by(Student.created_at.desc()).offset(offset).limit(limit).all()
    return request.app.state.templates.TemplateResponse("students/list.html", {"request": request, "items": items, "q": q or "", "page": page, "size": size, "total": total})

@router.get("/subjects", response_class=HTMLResponse)
def subjects_page(request: Request, q: Optional[str] = None, page: int = 1, size: int = 10,
                  db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    query = db.query(Subject)
    if q:
        like = f"%{q}%"
        query = query.filter((Subject.name.ilike(like)) | (Subject.code.ilike(like)))
    total = query.count()
    offset, limit = paginate(page, size)
    items = query.order_by(Subject.code.asc()).offset(offset).limit(limit).all()
    return request.app.state.templates.TemplateResponse("subjects/list.html", {"request": request, "items": items, "q": q or "", "page": page, "size": size, "total": total})

@router.get("/sections", response_class=HTMLResponse)
def sections_page(request: Request, q: Optional[str] = None, page: int = 1, size: int = 10,
                  db: Session = Depends(get_db), _=Depends(require_role("admin","staff","viewer"))):
    query = db.query(Section)
    if q:
        like = f"%{q}%"
        query = query.filter(Section.name.ilike(like))
    total = query.count()
    offset, limit = paginate(page, size)
    items = query.order_by(Section.name.asc()).offset(offset).limit(limit).all()
    return request.app.state.templates.TemplateResponse("sections/list.html", {"request": request, "items": items, "q": q or "", "page": page, "size": size, "total": total})

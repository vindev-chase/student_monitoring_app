from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db, require_role
from app.config import get_settings
from app.services.google_sheets import read_sheet_rows
from app.models import Student

router = APIRouter(prefix="/sync", tags=["sync"])

@router.post("/google")
def sync_google(db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    settings = get_settings()
    if not (settings.GOOGLE_SHEETS_KEYFILE_PATH and settings.GOOGLE_SHEETS_SPREADSHEET_ID and settings.GOOGLE_SHEETS_WORKSHEET_NAME):
        raise HTTPException(400, "Google Sheets settings not configured")
    rows = read_sheet_rows(settings.GOOGLE_SHEETS_KEYFILE_PATH, settings.GOOGLE_SHEETS_SPREADSHEET_ID, settings.GOOGLE_SHEETS_WORKSHEET_NAME)
    inserted = 0
    for row in rows:
        # Map these fields to your sheet's headers (adjust as needed)
        student_id = str(row.get("Student ID") or row.get("student_id") or "").strip()
        name = (row.get("Name") or row.get("name") or "").strip()
        email = (row.get("Email") or row.get("email") or "").strip()
        phone = (row.get("Phone") or row.get("phone") or "").strip()
        if not student_id or not name:
            continue
        exists = db.query(Student).filter(Student.student_id == student_id).first()
        if exists:
            continue
        db.add(Student(student_id=student_id, name=name, email=email, phone=phone)); inserted += 1
    db.commit()
    return {"inserted": inserted, "rows_scanned": len(rows)}

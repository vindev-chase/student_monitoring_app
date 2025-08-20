import typer
import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models import User, Student, Subject, Section
from app.auth.hashing import get_password_hash
from app.config import get_settings
from app.services.google_sheets import read_sheet_rows

app = typer.Typer(help="Management commands")

@app.command()
def create_admin(email: str, password: str, role: str = typer.Option("admin", help="admin|staff|viewer")):
    """Create a user (default role=admin)."""
    init_db()
    db: Session = SessionLocal()
    try:
        exists = db.query(User).filter(User.email == email).first()
        if exists:
            typer.echo("User already exists")
            raise typer.Exit(1)
        user = User(email=email, hashed_password=get_password_hash(password), role=role)
        db.add(user); db.commit()
        typer.echo(f"Created {role} user: {email}")
    finally:
        db.close()

@app.command()
def import_csv(kind: str = typer.Argument(..., help="students|subjects|sections"), path: str = typer.Option(..., "--path")):
    """Import CSV into the DB."""
    init_db()
    df = pd.read_csv(path)
    db: Session = SessionLocal()
    inserted = 0
    try:
        if kind == "students":
            for _, r in df.iterrows():
                student_id = str(r.get("student_id") or "").strip()
                name = str(r.get("name") or "").strip()
                email = str(r.get("email") or "").strip() or None
                phone = str(r.get("phone") or "").strip() or None
                if not student_id or not name:
                    continue
                if db.query(Student).filter(Student.student_id == student_id).first():
                    continue
                db.add(Student(student_id=student_id, name=name, email=email, phone=phone)); inserted += 1
        elif kind == "subjects":
            for _, r in df.iterrows():
                code = str(r.get("code") or "").strip()
                name = str(r.get("name") or "").strip()
                units = int(r.get("units") or 0)
                if not code or not name:
                    continue
                if db.query(Subject).filter(Subject.code == code).first():
                    continue
                db.add(Subject(code=code, name=name, units=units)); inserted += 1
        elif kind == "sections":
            for _, r in df.iterrows():
                name = str(r.get("name") or "").strip()
                if not name:
                    continue
                if db.query(Section).filter(Section.name == name).first():
                    continue
                db.add(Section(name=name)); inserted += 1
        else:
            typer.echo("Unknown kind. Use students|subjects|sections")
            raise typer.Exit(1)
        db.commit()
        typer.echo(f"Inserted: {inserted}")
    finally:
        db.close()

@app.command()
def sync_google():
    """Pull rows from Google Sheets and insert students.

    Configure GOOGLE_SHEETS_* in .env first."""
    init_db()
    settings = get_settings()
    if not (settings.GOOGLE_SHEETS_KEYFILE_PATH and settings.GOOGLE_SHEETS_SPREADSHEET_ID and settings.GOOGLE_SHEETS_WORKSHEET_NAME):
        typer.echo("Google Sheets not configured in .env"); raise typer.Exit(1)
    rows = read_sheet_rows(settings.GOOGLE_SHEETS_KEYFILE_PATH, settings.GOOGLE_SHEETS_SPREADSHEET_ID, settings.GOOGLE_SHEETS_WORKSHEET_NAME)
    db: Session = SessionLocal()
    inserted = 0
    try:
        for row in rows:
            student_id = str(row.get("Student ID") or row.get("student_id") or "").strip()
            name = (row.get("Name") or row.get("name") or "").strip()
            email = (row.get("Email") or row.get("email") or "").strip() or None
            phone = (row.get("Phone") or row.get("phone") or "").strip() or None
            if not student_id or not name:
                continue
            if db.query(Student).filter(Student.student_id == student_id).first():
                continue
            db.add(Student(student_id=student_id, name=name, email=email, phone=phone)); inserted += 1
        db.commit()
        typer.echo(f"Inserted from Google: {inserted} / scanned {len(rows)}")
    finally:
        db.close()

if __name__ == "__main__":
    app()

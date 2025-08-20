# app/utils/create_user.py
import argparse
from app.database import SessionLocal, engine
from app.models import Base, User
from app.security import get_password_hash

def create_user(email: str, password: str, role: str = "viewer"):
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"❌ User '{email}' already exists.")
            return

        hashed_password = get_password_hash(password)
        user = User(email=email, hashed_password=hashed_password, role=role)
        db.add(user)
        db.commit()
        print(f"✅ User '{email}' created successfully with role '{role}'.")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a new user")
    parser.add_argument("--email", required=True, help="User email")
    parser.add_argument("--password", required=True, help="Password")
    parser.add_argument("--role", default="viewer", help="User role (admin/staff/viewer)")

    args = parser.parse_args()
    create_user(args.email, args.password, args.role)

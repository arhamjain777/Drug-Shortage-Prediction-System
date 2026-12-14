"""Temporary deployment entry point for the demo administrator recovery."""
import os
from sqlalchemy import select
from backend.app.core.security import hash_password, verify_password
from backend.app.db.session import SessionLocal
from backend.app.models import User


def reset_admin():
    password = os.environ["MEDIWATCH_ADMIN_PASSWORD"]
    if not 10 <= len(password) <= 200:
        raise ValueError("Invalid recovery credential length")
    with SessionLocal.begin() as db:
        admin = db.scalars(select(User).where(
            User.email == "admin@mediwatch.local",
            User.role == "admin", User.is_active.is_(True),
        ).with_for_update()).one()
        admin.password_hash = hash_password(password)
    with SessionLocal() as db:
        saved = db.scalars(select(User.password_hash).where(
            User.email == "admin@mediwatch.local"
        )).one()
        if not verify_password(password, saved):
            raise RuntimeError("Stored password verification failed")
    print("MediWatch admin recovery verified against committed hash", flush=True)


if __name__ == "__main__":
    reset_admin()
    os.execlp("uvicorn", "uvicorn", "backend.app.main:app",
              "--host", "0.0.0.0", "--port", os.getenv("PORT", "8000"))

from typing import Dict

from .db import SessionLocal
from .models import User
from schemas.users import user as UserSchema
from sqlalchemy.exc import IntegrityError


def create_user(user: UserSchema) -> Dict:
    db = SessionLocal()
    try:
        db_user = User(username=user.username, email=user.email)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"id": db_user.id, "username": db_user.username, "email": db_user.email}
    except IntegrityError:
        db.rollback()
        # indicate duplicate user to caller
        return None
    finally:
        db.close()


def user_exists(username: str) -> bool:
    db = SessionLocal()
    try:
        return db.query(User).filter(User.username == username).first() is not None
    finally:
        db.close()
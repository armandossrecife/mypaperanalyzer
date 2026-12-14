from sqlalchemy.orm import Session
from app.db.models import User
from app.core.security import get_password_hash, verify_password

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, name: str, email: str, password: str):
    hashed_password = get_password_hash(password)
    db_user = User(name=name, email=email, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def change_password(db: Session, user: User, current_password: str, new_password: str) -> bool:
    if not verify_password(current_password, user.password_hash):
        return False
    try:
        user.password_hash = get_password_hash(new_password)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return True

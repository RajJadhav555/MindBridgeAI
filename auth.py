from passlib.context import CryptContext
from database import User, UserRole, get_db, close_db
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)

def create_user(email: str, username: str, password: str, full_name: str = "", role: UserRole = UserRole.PATIENT) -> Optional[User]:
    """Create a new user."""
    db = get_db()
    try:
        existing_user = db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()
        
        if existing_user:
            return None
        
        hashed_password = hash_password(password)
        user = User(
            email=email,
            username=username,
            hashed_password=hashed_password,
            full_name=full_name,
            role=role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        db.rollback()
        return None
    finally:
        close_db(db)

def authenticate_user(username_or_email: str, password: str) -> Optional[User]:
    """Authenticate a user."""
    db = get_db()
    try:
        user = db.query(User).filter(
            (User.email == username_or_email) | (User.username == username_or_email)
        ).first()
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        user.last_login = datetime.utcnow()
        db.commit()
        return user
    except Exception as e:
        return None
    finally:
        close_db(db)

def get_user_by_id(user_id: int) -> Optional[User]:
    """Get user by ID."""
    db = get_db()
    try:
        return db.query(User).filter(User.id == user_id).first()
    finally:
        close_db(db)

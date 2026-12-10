from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User
from app.core.security import hash_password, verify_password


def register_user(db: Session, data):
    email = str(data.email).lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise ValueError("An account with this email already exists.")

    user = User(
        full_name=data.full_name.strip(),
        email=email,
        phone_number=data.phone_number,
        password_hash=hash_password(data.password),
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise ValueError(
            "The email or phone number is already registered."
        )

    return user


def authenticate_user(db: Session, email: str, password: str):
    user = db.scalar(
        select(User).where(User.email == email.lower())
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user

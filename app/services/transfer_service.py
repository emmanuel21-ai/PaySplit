from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.transfer import Transfer
from app.models.user import User


def list_transfers(db: Session, user: User):
    statement = (
        select(Transfer)
        .where(Transfer.user_id == user.id)
        .order_by(Transfer.created_at.desc())
    )

    return db.scalars(statement).all()


def get_transfer(db: Session, user: User, transfer_id: UUID):
    statement = select(Transfer).where(
        Transfer.id == transfer_id,
        Transfer.user_id == user.id,
    )

    return db.scalar(statement)

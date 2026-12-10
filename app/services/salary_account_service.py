from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.salary_account import SalaryAccount
from app.models.user import User


def get_salary_account(db: Session, user: User):
    statement = select(SalaryAccount).where(
        SalaryAccount.user_id == user.id
    )

    return db.scalar(statement)


def list_salary_accounts(db: Session, user: User):
    statement = (
        select(SalaryAccount)
        .where(SalaryAccount.user_id == user.id)
        .order_by(SalaryAccount.created_at.desc())
    )

    return db.scalars(statement).all()

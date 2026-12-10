from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.salary_account import SalaryAccountResponse
from app.services.salary_account_service import (
    get_salary_account,
    list_salary_accounts,
)

router = APIRouter(
    prefix="/salary-accounts",
    tags=["Salary Accounts"],
)


@router.get("/", response_model=list[SalaryAccountResponse])
def read_salary_accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_salary_accounts(db, current_user)


@router.get("/me", response_model=SalaryAccountResponse)
def read_my_salary_account(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    account = get_salary_account(db, current_user)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="No salary collection account has been assigned yet.",
        )

    return account

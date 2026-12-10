from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.services.kyc_service import get_kyc_details

router = APIRouter(prefix="/kyc", tags=["KYC"])


@router.get("/me")
def read_kyc_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_kyc_details(current_user)

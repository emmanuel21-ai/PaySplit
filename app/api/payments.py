from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.schemas.payment import SalaryPaymentEvent
from app.services.payment_service import process_salary_payment

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/salary/webhook")
def salary_webhook(
    event: SalaryPaymentEvent,
    db: Session = Depends(get_db),
):
    if not settings.PAYMENT_WEBHOOK_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="Salary payment webhook is disabled until provider signature verification is configured.",
        )

    raise HTTPException(
        status_code=503,
        detail="Verified provider webhook processing is not yet implemented.",
    )

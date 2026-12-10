from uuid import UUID

from sqlalchemy.orm import Session

from app.models.transfer import Transfer
from app.models.user import User
from app.services.email_service import (
    send_transfer_status_email,
    EmailNotificationError,
)


def update_transfer_status(
    db: Session,
    transfer_id: UUID,
    new_status: str,
    failure_reason: str | None = None,
):
    allowed_statuses = {"pending", "processing", "successful", "failed"}

    if new_status not in allowed_statuses:
        raise ValueError("Invalid transfer status.")

    transfer = db.get(Transfer, transfer_id)

    if transfer is None:
        raise ValueError("Transfer not found.")

    previous_status = transfer.status

    if previous_status in {"successful", "failed"}:
        if previous_status != new_status:
            raise ValueError("A completed transfer cannot change status.")
        return transfer

    transfer.status = new_status
    transfer.failure_reason = failure_reason if new_status == "failed" else None

    try:
        db.commit()
        db.refresh(transfer)
    except Exception:
        db.rollback()
        raise

    if previous_status != new_status and new_status in {"successful", "failed"}:
        user = db.get(User, transfer.user_id)

        if user and user.email:
            try:
                send_transfer_status_email(
                    to_email=user.email,
                    amount=str(transfer.amount),
                    status=new_status,
                    reference=str(transfer.provider_reference or transfer.id),
                )
            except EmailNotificationError:
                # The transfer status remains saved even if email delivery fails.
                pass

    return transfer

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.transfer import TransferResponse
from app.services.transfer_service import (
    list_transfers,
    get_transfer,
)

router = APIRouter(prefix="/transfers", tags=["Transfers"])


@router.get("/", response_model=list[TransferResponse])
def read_transfers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_transfers(db, current_user)


@router.get("/{transfer_id}", response_model=TransferResponse)
def read_transfer(
    transfer_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transfer = get_transfer(db, current_user, transfer_id)

    if transfer is None:
        raise HTTPException(
            status_code=404,
            detail="Transfer not found.",
        )

    return transfer

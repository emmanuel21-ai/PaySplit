from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.schemas.scheduled_split import ScheduledSplitCreate, ScheduledSplitResponse
from app.services.scheduled_split_service import (
    create_scheduled_split,
    list_scheduled_splits,
    cancel_scheduled_split,
)

router = APIRouter(prefix="/scheduled-splits", tags=["Scheduled Splits"])

@router.post("/", response_model=ScheduledSplitResponse, status_code=status.HTTP_201_CREATED)
def schedule_split(
    payload: ScheduledSplitCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return create_scheduled_split(db, current_user.id, payload.amount, payload.scheduled_for)

@router.get("/", response_model=list[ScheduledSplitResponse])
def get_scheduled_splits(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return list_scheduled_splits(db, current_user.id)

@router.delete("/{split_id}", response_model=ScheduledSplitResponse)
def cancel_split(
    split_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        item = cancel_scheduled_split(db, current_user.id, split_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    if item is None:
        raise HTTPException(status_code=404, detail="Scheduled split not found.")
    return item

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.split_rule import (
    SplitRuleCreate,
    SplitRuleUpdate,
    SplitRuleResponse,
)
from app.services.split_rule_service import (
    create_split_rule,
    list_split_rules,
    get_split_rule,
    update_split_rule,
    delete_split_rule,
)

router = APIRouter(prefix="/split-rules", tags=["Split Rules"])


@router.post("/", response_model=SplitRuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(
    data: SplitRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_split_rule(db, current_user.id, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/", response_model=list[SplitRuleResponse])
def get_rules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_split_rules(db, current_user.id)


@router.get("/{rule_id}", response_model=SplitRuleResponse)
def get_rule(
    rule_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rule = get_split_rule(db, current_user.id, rule_id)

    if not rule:
        raise HTTPException(status_code=404, detail="Split rule not found.")

    return rule


@router.patch("/{rule_id}", response_model=SplitRuleResponse)
def edit_rule(
    rule_id: UUID,
    data: SplitRuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        rule = update_split_rule(db, current_user.id, rule_id, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not rule:
        raise HTTPException(status_code=404, detail="Split rule not found.")

    return rule


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_rule(
    rule_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_split_rule(db, current_user.id, rule_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Split rule not found.")

    return None

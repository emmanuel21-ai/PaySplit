from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.scheduled_split import ScheduledSplit
from app.models.split_rule import SplitRule
from app.services.split_engine import calculate_salary_split

def create_scheduled_split(db: Session, user_id, amount: Decimal, scheduled_for):
    item = ScheduledSplit(
        user_id=user_id,
        amount=amount,
        scheduled_for=scheduled_for,
        status="pending",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

def list_scheduled_splits(db: Session, user_id):
    return db.scalars(
        select(ScheduledSplit)
        .where(ScheduledSplit.user_id == user_id)
        .order_by(ScheduledSplit.created_at.desc())
    ).all()

def cancel_scheduled_split(db: Session, user_id, split_id):
    item = db.scalar(
        select(ScheduledSplit).where(
            ScheduledSplit.id == split_id,
            ScheduledSplit.user_id == user_id
        )
    )
    if item is None:
        return None
    if item.status != "pending":
        raise ValueError("Only pending scheduled splits can be cancelled.")
    item.status = "cancelled"
    db.commit()
    db.refresh(item)
    return item

def process_due_scheduled_splits(db: Session):
    now = datetime.now(timezone.utc)
    due_items = db.scalars(
        select(ScheduledSplit)
        .where(
            ScheduledSplit.status == "pending",
            ScheduledSplit.scheduled_for <= now
        )
        .order_by(ScheduledSplit.scheduled_for)
        .with_for_update(skip_locked=True)
    ).all()

    processed = 0
    for item in due_items:
        try:
            rules = db.scalars(
                select(SplitRule)
                .where(
                    SplitRule.user_id == item.user_id,
                    SplitRule.is_active.is_(True)
                )
                .order_by(SplitRule.priority)
            ).all()

            calculation = calculate_salary_split(Decimal(item.amount), rules)
            item.result = {
                "salary": str(calculation["salary"]),
                "total_allocated": str(calculation["total_allocated"]),
                "remaining_balance": str(calculation["remaining_balance"]),
                "allocations": [
                    {
                        "rule_id": str(a["rule_id"]),
                        "beneficiary_id": str(a["beneficiary_id"]) if a["beneficiary_id"] else None,
                        "destination": a["destination"],
                        "rule_type": a["rule_type"],
                        "amount": str(a["amount"]),
                        "priority": a["priority"]
                    }
                    for a in calculation["allocations"]
                ],
                "execution_mode": "sandbox_calculation_only"
            }
            item.status = "completed"
            item.executed_at = now
            item.error_message = None
        except Exception as exc:
            item.status = "failed"
            item.error_message = str(exc)[:1000]
            item.executed_at = now
        processed += 1

    if processed:
        db.commit()
    return processed

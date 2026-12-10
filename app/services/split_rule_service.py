from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.split_rule import SplitRule
from app.models.beneficiary import Beneficiary
from app.services.audit_service import record_audit


def create_split_rule(db: Session, user_id: UUID, data):
    if data.beneficiary_id:
        beneficiary = db.scalar(
            select(Beneficiary).where(
                Beneficiary.id == data.beneficiary_id,
                Beneficiary.user_id == user_id,
                Beneficiary.status == "active",
            )
        )
        if not beneficiary:
            raise ValueError("Active beneficiary not found.")

    rule = SplitRule(
        user_id=user_id,
        beneficiary_id=data.beneficiary_id,
        destination=data.destination,
        rule_type=data.rule_type,
        amount=data.amount,
        percentage=data.percentage,
        priority=data.priority,
        is_active=True,
    )

    db.add(rule)
    db.flush()

    record_audit(
        db,
        action="split_rule_created",
        resource_type="split_rule",
        user_id=user_id,
        resource_id=rule.id,
    )

    db.commit()
    db.refresh(rule)
    return rule


def list_split_rules(db: Session, user_id: UUID):
    return list(
        db.scalars(
            select(SplitRule)
            .where(SplitRule.user_id == user_id)
            .order_by(SplitRule.priority.asc(), SplitRule.created_at.asc())
        ).all()
    )


def get_split_rule(db: Session, user_id: UUID, rule_id: UUID):
    return db.scalar(
        select(SplitRule).where(
            SplitRule.id == rule_id,
            SplitRule.user_id == user_id,
        )
    )


def update_split_rule(db: Session, user_id: UUID, rule_id: UUID, data):
    rule = get_split_rule(db, user_id, rule_id)

    if not rule:
        return None

    updates = data.model_dump(exclude_unset=True)

    if "beneficiary_id" in updates and updates["beneficiary_id"] is not None:
        beneficiary = db.scalar(
            select(Beneficiary).where(
                Beneficiary.id == updates["beneficiary_id"],
                Beneficiary.user_id == user_id,
                Beneficiary.status == "active",
            )
        )
        if not beneficiary:
            raise ValueError("Active beneficiary not found.")

    for field, value in updates.items():
        setattr(rule, field, value)

    record_audit(
        db,
        action="split_rule_updated",
        resource_type="split_rule",
        user_id=user_id,
        resource_id=rule.id,
    )

    db.commit()
    db.refresh(rule)
    return rule


def delete_split_rule(db: Session, user_id: UUID, rule_id: UUID):
    rule = get_split_rule(db, user_id, rule_id)

    if not rule:
        return False

    record_audit(
        db,
        action="split_rule_deleted",
        resource_type="split_rule",
        user_id=user_id,
        resource_id=rule.id,
    )

    db.delete(rule)
    db.commit()
    return True

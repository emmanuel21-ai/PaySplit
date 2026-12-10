from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Beneficiary, User
from app.core.encryption import encrypt_account_number
from app.services.audit_service import record_audit


def create_beneficiary(db: Session, user: User, data):
    beneficiary = Beneficiary(
        user_id=user.id,
        name=data.name.strip(),
        bank_name=data.bank_name.strip(),
        account_number_encrypted=encrypt_account_number(data.account_number),
        bank_code=data.bank_code.strip(),
        status="active",
    )

    db.add(beneficiary)
    db.flush()

    record_audit(
        db,
        action="beneficiary_created",
        resource_type="beneficiary",
        user_id=user.id,
        resource_id=beneficiary.id,
    )

    db.commit()
    db.refresh(beneficiary)
    return beneficiary


def get_user_beneficiaries(db: Session, user: User):
    return db.scalars(
        select(Beneficiary)
        .where(Beneficiary.user_id == user.id)
        .order_by(Beneficiary.created_at.desc())
    ).all()


def get_beneficiary(db: Session, user: User, beneficiary_id):
    return db.scalar(
        select(Beneficiary).where(
            Beneficiary.id == beneficiary_id,
            Beneficiary.user_id == user.id,
        )
    )


def update_beneficiary(db: Session, beneficiary: Beneficiary, data):
    changes = data.model_dump(exclude_unset=True)

    if "name" in changes and changes["name"] is not None:
        beneficiary.name = changes["name"].strip()

    if "bank_name" in changes and changes["bank_name"] is not None:
        beneficiary.bank_name = changes["bank_name"].strip()

    if "bank_code" in changes and changes["bank_code"] is not None:
        beneficiary.bank_code = changes["bank_code"].strip()

    if "account_number" in changes and changes["account_number"] is not None:
        beneficiary.account_number_encrypted = encrypt_account_number(
            changes["account_number"]
        )

    record_audit(
        db,
        action="beneficiary_updated",
        resource_type="beneficiary",
        user_id=beneficiary.user_id,
        resource_id=beneficiary.id,
    )

    db.commit()
    db.refresh(beneficiary)
    return beneficiary


def deactivate_beneficiary(db: Session, beneficiary: Beneficiary):
    beneficiary.status = "inactive"

    record_audit(
        db,
        action="beneficiary_deactivated",
        resource_type="beneficiary",
        user_id=beneficiary.user_id,
        resource_id=beneficiary.id,
    )

    db.commit()

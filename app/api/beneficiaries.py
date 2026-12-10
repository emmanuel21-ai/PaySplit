from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models import User
from app.schemas.beneficiary import (
    BeneficiaryCreate,
    BeneficiaryUpdate,
    BeneficiaryResponse,
)
from app.core.encryption import decrypt_account_number
from app.services.beneficiary_service import (
    create_beneficiary,
    get_user_beneficiaries,
    get_beneficiary,
    update_beneficiary,
    deactivate_beneficiary,
)

router = APIRouter(prefix="/beneficiaries", tags=["Beneficiaries"])


def format_beneficiary(beneficiary):
    return {
        "id": beneficiary.id,
        "name": beneficiary.name,
        "bank_name": beneficiary.bank_name,
        "account_last4": decrypt_account_number(beneficiary.account_number_encrypted)[-4:],
        "bank_code": beneficiary.bank_code,
        "status": beneficiary.status,
        "created_at": beneficiary.created_at,
    }


@router.post("/", response_model=BeneficiaryResponse, status_code=201)
def add_beneficiary(
    data: BeneficiaryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    beneficiary = create_beneficiary(db, current_user, data)
    return format_beneficiary(beneficiary)


@router.get("/", response_model=list[BeneficiaryResponse])
def list_beneficiaries(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    beneficiaries = get_user_beneficiaries(db, current_user)
    return [format_beneficiary(item) for item in beneficiaries]


@router.get("/{beneficiary_id}", response_model=BeneficiaryResponse)
def read_beneficiary(
    beneficiary_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    beneficiary = get_beneficiary(db, current_user, beneficiary_id)

    if beneficiary is None:
        raise HTTPException(status_code=404, detail="Beneficiary not found.")

    return format_beneficiary(beneficiary)


@router.patch("/{beneficiary_id}", response_model=BeneficiaryResponse)
def edit_beneficiary(
    beneficiary_id: UUID,
    data: BeneficiaryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    beneficiary = get_beneficiary(db, current_user, beneficiary_id)

    if beneficiary is None:
        raise HTTPException(status_code=404, detail="Beneficiary not found.")

    if beneficiary.status != "active":
        raise HTTPException(status_code=400, detail="Inactive beneficiary cannot be edited.")

    if not data.model_dump(exclude_unset=True):
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")

    beneficiary = update_beneficiary(db, beneficiary, data)
    return format_beneficiary(beneficiary)


@router.delete("/{beneficiary_id}")
def remove_beneficiary(
    beneficiary_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    beneficiary = get_beneficiary(db, current_user, beneficiary_id)

    if beneficiary is None:
        raise HTTPException(status_code=404, detail="Beneficiary not found.")

    if beneficiary.status == "inactive":
        raise HTTPException(status_code=400, detail="Beneficiary is already inactive.")

    deactivate_beneficiary(db, beneficiary)

    return {"message": "Beneficiary deactivated successfully."}


from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.ledger_transaction import LedgerTransaction
from app.models.ledger_entry import LedgerEntry
from app.models.ledger_account import LedgerAccount

router = APIRouter(prefix="/transactions", tags=["Transactions"])


def transaction_query(current_user):
    wallet_codes = (
        select(LedgerAccount.account_code)
        .where(LedgerAccount.user_id == current_user.id)
    )

    return (
        select(LedgerTransaction)
        .join(LedgerEntry, LedgerEntry.transaction_id == LedgerTransaction.id)
        .join(LedgerAccount, LedgerAccount.id == LedgerEntry.account_id)
        .where(LedgerAccount.account_code.in_(wallet_codes))
        .distinct()
    )


def receipt_data(db, transaction):
    entries = db.scalars(
        select(LedgerEntry).where(
            LedgerEntry.transaction_id == transaction.id
        )
    ).all()

    return {
        "reference": transaction.reference,
        "type": transaction.transaction_type,
        "description": transaction.description,
        "currency": transaction.currency,
        "status": transaction.status,
        "created_at": transaction.created_at,
        "entries": [
            {
                "side": entry.side,
                "amount": str(entry.amount),
            }
            for entry in entries
        ],
    }


@router.get("/")
def transaction_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transactions = db.scalars(
        transaction_query(current_user).order_by(
            LedgerTransaction.created_at.desc()
        )
    ).all()

    return [receipt_data(db, transaction) for transaction in transactions]


@router.get("/{reference}/receipt")
def transaction_receipt(
    reference: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    transaction = db.scalar(
        transaction_query(current_user).where(
            LedgerTransaction.reference == reference
        )
    )

    if not transaction:
        raise HTTPException(status_code=404, detail="Receipt not found.")

    return receipt_data(db, transaction)

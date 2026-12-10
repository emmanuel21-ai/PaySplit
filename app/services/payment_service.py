from decimal import Decimal
from uuid import uuid4, UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.salary_account import SalaryAccount
from app.models.wallet import Wallet
from app.models.ledger_account import LedgerAccount
from app.models.ledger_transaction import LedgerTransaction
from app.models.ledger_entry import LedgerEntry
from app.models.split_rule import SplitRule
from app.models.transfer import Transfer
from app.models.user import User
from app.schemas.payment import SalaryPaymentEvent
from app.services.split_engine import calculate_salary_split
from app.services.email_service import (
    send_salary_received_email,
    EmailNotificationError,
)


def get_or_create_ledger_account(
    db, code, name, account_type, currency, user_id=None
):
    account = db.scalar(
        select(LedgerAccount).where(
            LedgerAccount.account_code == code
        )
    )

    if not account:
        account = LedgerAccount(
            user_id=user_id,
            account_code=code,
            name=name,
            account_type=account_type,
            currency=currency,
        )
        db.add(account)
        db.flush()

    return account


def process_salary_payment(db: Session, event: SalaryPaymentEvent):
    try:
        existing = db.scalar(
            select(LedgerTransaction).where(
                LedgerTransaction.idempotency_key == event.event_id
            )
        )

        if existing:
            return {
                "duplicate": True,
                "reference": existing.reference,
                "status": existing.status,
            }

        salary_account = db.scalar(
            select(SalaryAccount).where(
                SalaryAccount.provider_account_id == event.provider_account_id
            )
        )

        if not salary_account or salary_account.status != "active":
            raise ValueError("Active salary account not found.")

        if salary_account.currency != event.currency:
            raise ValueError("Payment currency does not match salary account.")

        amount = Decimal(str(event.amount)).quantize(Decimal("0.01"))

        if amount <= 0:
            raise ValueError("Payment amount must be positive.")

        wallet = db.scalar(
            select(Wallet)
            .where(Wallet.user_id == salary_account.user_id)
            .with_for_update()
        )

        if not wallet or wallet.status != "active":
            raise ValueError("Active wallet not found.")

        rules = list(
            db.scalars(
                select(SplitRule)
                .where(
                    SplitRule.user_id == salary_account.user_id,
                    SplitRule.is_active.is_(True),
                )
                .order_by(SplitRule.priority.asc())
            ).all()
        )

        split_result = calculate_salary_split(amount, rules)

        clearing = get_or_create_ledger_account(
            db,
            f"provider-clearing:{salary_account.provider}:{event.currency}",
            "Provider Collection Account",
            "asset",
            event.currency,
        )

        wallet_code = f"wallet:{salary_account.user_id}:{event.currency}"

        wallet_ledger = get_or_create_ledger_account(
            db,
            wallet_code,
            "Customer Wallet",
            "liability",
            event.currency,
            salary_account.user_id,
        )

        payin = LedgerTransaction(
            reference=f"PAYIN-{uuid4().hex.upper()}",
            idempotency_key=event.event_id,
            transaction_type="salary_payin",
            description=event.description,
            currency=event.currency,
            status="posted",
        )
        db.add(payin)
        db.flush()

        db.add_all([
            LedgerEntry(
                transaction_id=payin.id,
                account_id=clearing.id,
                side="debit",
                amount=amount,
            ),
            LedgerEntry(
                transaction_id=payin.id,
                account_id=wallet_ledger.id,
                side="credit",
                amount=amount,
            ),
        ])

        allocation_records = []

        for allocation in split_result["allocations"]:
            allocated_amount = allocation["amount"]

            if allocated_amount <= 0:
                continue

            destination = allocation["destination"]
            rule_id = allocation["rule_id"]
            beneficiary_id = allocation.get("beneficiary_id")

            destination_code = (
                f"allocation:{salary_account.user_id}:"
                f"{rule_id}:{event.currency}"
            )

            destination_ledger = get_or_create_ledger_account(
                db,
                destination_code,
                f"Pending allocation - {destination}",
                "liability",
                event.currency,
                salary_account.user_id,
            )

            split_transaction = LedgerTransaction(
                reference=f"SPLIT-{uuid4().hex.upper()}",
                idempotency_key=f"{event.event_id}:split:{rule_id}",
                transaction_type="salary_split",
                description=f"Salary allocation to {destination}",
                currency=event.currency,
                status="posted",
            )
            db.add(split_transaction)
            db.flush()

            db.add_all([
                LedgerEntry(
                    transaction_id=split_transaction.id,
                    account_id=wallet_ledger.id,
                    side="debit",
                    amount=allocated_amount,
                ),
                LedgerEntry(
                    transaction_id=split_transaction.id,
                    account_id=destination_ledger.id,
                    side="credit",
                    amount=allocated_amount,
                ),
            ])

            transfer_id = None
            transfer_status = "pending_execution"

            if beneficiary_id:
                transfer = Transfer(
                    user_id=salary_account.user_id,
                    beneficiary_id=UUID(str(beneficiary_id)),
                    ledger_transaction_id=split_transaction.id,
                    amount=allocated_amount,
                    currency=event.currency,
                    status="pending",
                )
                db.add(transfer)
                db.flush()

                transfer_id = str(transfer.id)
                transfer_status = "pending"

            allocation_records.append({
                "rule_id": rule_id,
                "destination": destination,
                "amount": str(allocated_amount),
                "transfer_id": transfer_id,
                "status": transfer_status,
            })

        wallet.balance = (
            Decimal(str(wallet.balance))
            + split_result["remaining_balance"]
        )

        db.commit()

        user = db.get(User, salary_account.user_id)

        if user and user.email and user.email_verified:
            try:
                send_salary_received_email(
                    to_email=user.email,
                    amount=str(amount),
                    currency=event.currency,
                )
            except EmailNotificationError:
                pass

        return {
            "duplicate": False,
            "reference": payin.reference,
            "status": "posted",
            "salary_received": str(amount),
            "total_allocated": str(split_result["total_allocated"]),
            "remaining_wallet_balance": str(wallet.balance),
            "allocations": allocation_records,
        }

    except Exception:
        db.rollback()
        raise

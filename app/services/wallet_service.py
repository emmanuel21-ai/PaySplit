from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Wallet, User


def get_or_create_wallet(db: Session, user: User) -> Wallet:
    wallet = db.scalar(
        select(Wallet).where(Wallet.user_id == user.id)
    )

    if wallet:
        return wallet

    wallet = Wallet(
        user_id=user.id,
        currency="NGN",
        balance=0,
        status="active"
    )

    db.add(wallet)
    db.commit()
    db.refresh(wallet)

    return wallet

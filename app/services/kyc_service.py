from decimal import Decimal

from app.models.user import User


TIER_LIMITS = {
    1: {
        "daily_limit": Decimal("50000.00"),
        "monthly_limit": Decimal("200000.00"),
    },
    2: {
        "daily_limit": Decimal("500000.00"),
        "monthly_limit": Decimal("2000000.00"),
    },
    3: {
        "daily_limit": Decimal("5000000.00"),
        "monthly_limit": Decimal("20000000.00"),
    },
}


def get_kyc_details(user: User):
    limits = TIER_LIMITS.get(user.tier, TIER_LIMITS[1])

    return {
        "kyc_status": user.kyc_status,
        "verification_completed": user.kyc_status == "verified",
        "account_tier": user.tier,
        "daily_transaction_limit": limits["daily_limit"],
        "monthly_transaction_limit": limits["monthly_limit"],
    }


def check_transaction_limit(user: User, amount: Decimal):
    limits = TIER_LIMITS.get(user.tier, TIER_LIMITS[1])

    if user.kyc_status != "verified":
        raise ValueError("Complete KYC verification before making transactions.")

    if amount <= 0:
        raise ValueError("Transaction amount must be greater than zero.")

    if amount > limits["daily_limit"]:
        raise ValueError("Transaction exceeds your daily tier limit.")

    return True

from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.services.split_engine import calculate_salary_split


def make_rule(rule_type, amount, percentage, priority, destination):
    return SimpleNamespace(
        id=str(priority),
        is_active=True,
        priority=priority,
        rule_type=rule_type,
        amount=Decimal(amount),
        percentage=Decimal(percentage),
        beneficiary_id=None,
        destination=destination,
    )


def test_fixed_and_percentage_split():
    rules = [
        make_rule("fixed", "1000", "0", 1, "Savings"),
        make_rule("percentage", "0", "20", 2, "Investment"),
    ]

    result = calculate_salary_split(Decimal("10000"), rules)

    assert result["total_allocated"] == Decimal("3000.00")
    assert result["remaining_balance"] == Decimal("7000.00")


def test_split_rejects_zero_salary():
    with pytest.raises(ValueError):
        calculate_salary_split(Decimal("0"), [])


def test_split_rejects_percentage_over_100():
    rules = [
        make_rule("percentage", "0", "110", 1, "Savings"),
    ]

    with pytest.raises(ValueError):
        calculate_salary_split(Decimal("10000"), rules)

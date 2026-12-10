from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.scheduled_split import ScheduledSplitCreate


def test_scheduled_split_accepts_future_datetime():
    payload = ScheduledSplitCreate(
        amount=Decimal("5000.00"),
        scheduled_for=datetime.now(timezone.utc) + timedelta(hours=1)
    )
    assert payload.amount == Decimal("5000.00")


def test_scheduled_split_rejects_past_datetime():
    with pytest.raises(ValidationError):
        ScheduledSplitCreate(
            amount=Decimal("5000.00"),
            scheduled_for=datetime.now(timezone.utc) - timedelta(hours=1)
        )


def test_scheduled_split_rejects_datetime_without_timezone():
    with pytest.raises(ValidationError):
        ScheduledSplitCreate(
            amount=Decimal("5000.00"),
            scheduled_for=datetime.now() + timedelta(hours=1)
        )


def test_scheduled_split_rejects_zero_amount():
    with pytest.raises(ValidationError):
        ScheduledSplitCreate(
            amount=Decimal("0"),
            scheduled_for=datetime.now(timezone.utc) + timedelta(hours=1)
        )

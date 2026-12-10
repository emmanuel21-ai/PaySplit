from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Any
from uuid import UUID

class ScheduledSplitCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=2)
    scheduled_for: datetime

    @field_validator("scheduled_for")
    @classmethod
    def require_future_timezone(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("scheduled_for must include a timezone.")
        if value <= datetime.now(timezone.utc):
            raise ValueError("scheduled_for must be in the future.")
        return value

class ScheduledSplitResponse(BaseModel):
    id: UUID
    amount: Decimal
    scheduled_for: datetime
    status: str
    result: Any | None = None
    error_message: str | None = None
    executed_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

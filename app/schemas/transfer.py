import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    beneficiary_id: uuid.UUID
    amount: Decimal
    currency: str
    status: Literal["pending", "processing", "successful", "failed"]
    provider_reference: str | None
    failure_reason: str | None
    created_at: datetime
    updated_at: datetime

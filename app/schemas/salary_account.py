import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SalaryAccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    provider: str
    account_number: str
    bank_name: str
    currency: str
    status: str
    created_at: datetime

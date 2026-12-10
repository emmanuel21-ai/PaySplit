from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BeneficiaryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    bank_name: str = Field(min_length=2, max_length=120)
    account_number: str = Field(pattern=r"^\d{8,20}$")
    bank_code: str = Field(min_length=1, max_length=20)


class BeneficiaryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    bank_name: str | None = Field(default=None, min_length=2, max_length=120)
    account_number: str | None = Field(default=None, pattern=r"^\d{8,20}$")
    bank_code: str | None = Field(default=None, min_length=1, max_length=20)


class BeneficiaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    bank_name: str
    account_last4: str
    bank_code: str
    status: str
    created_at: datetime

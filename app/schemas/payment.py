from decimal import Decimal
from pydantic import BaseModel, Field


class SalaryPaymentEvent(BaseModel):
    event_id: str = Field(min_length=1, max_length=150)
    provider_account_id: str = Field(min_length=1, max_length=150)
    amount: Decimal = Field(gt=0)
    currency: str = "NGN"
    description: str = "Incoming salary payment"

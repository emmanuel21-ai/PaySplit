from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SplitRuleCreate(BaseModel):
    beneficiary_id: UUID | None = None
    destination: str = Field(min_length=2, max_length=30)
    rule_type: Literal["fixed", "percentage"]
    amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    percentage: Decimal = Field(default=Decimal("0.00"), ge=0, le=100)
    priority: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def validate_rule(self):
        if self.rule_type == "fixed":
            if self.amount <= 0 or self.percentage != 0:
                raise ValueError(
                    "Fixed rules require an amount greater than zero "
                    "and percentage must be zero."
                )

        if self.rule_type == "percentage":
            if self.percentage <= 0 or self.amount != 0:
                raise ValueError(
                    "Percentage rules require a percentage greater than zero "
                    "and amount must be zero."
                )

        return self


class SplitRuleUpdate(BaseModel):
    beneficiary_id: UUID | None = None
    destination: str | None = Field(default=None, min_length=2, max_length=30)
    rule_type: Literal["fixed", "percentage"] | None = None
    amount: Decimal | None = Field(default=None, ge=0)
    percentage: Decimal | None = Field(default=None, ge=0, le=100)
    priority: int | None = Field(default=None, ge=1)
    is_active: bool | None = None


class SplitRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    beneficiary_id: UUID | None
    destination: str
    rule_type: str
    amount: Decimal
    percentage: Decimal
    priority: int
    is_active: bool
    created_at: object

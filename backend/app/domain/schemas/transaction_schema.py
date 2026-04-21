import math

from pydantic import BaseModel, Field, field_validator


class TransactionSchema(BaseModel):
    date: str = Field(min_length=8)
    description: str = Field(min_length=1)
    amount: float
    currency: str = Field(min_length=3, max_length=3)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("date is required")
        return cleaned

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned or cleaned.lower() == "nan":
            raise ValueError("description is required")
        return cleaned

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("amount must be a finite number")
        return value

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) != 3:
            raise ValueError("currency must be a 3-letter code")
        return cleaned

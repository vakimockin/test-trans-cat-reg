from dataclasses import dataclass


@dataclass(slots=True)
class Transaction:
    date: str
    description: str
    amount: float
    currency: str
    category: str = "Other"
    confidence: float = 0.0

from app.infrastructure.llm.base import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    def categorize(self, transaction: dict) -> dict:
        description = transaction.get("description", "").lower()
        if "salary" in description:
            return {"category": "Salary", "confidence": 0.98}
        if "uber" in description or "taxi" in description:
            return {"category": "Transport", "confidence": 0.91}
        if "starbucks" in description or "restaurant" in description:
            return {"category": "Food & Drink", "confidence": 0.89}
        return {"category": "Other", "confidence": 0.6}

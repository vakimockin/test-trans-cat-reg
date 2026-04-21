from app.infrastructure.llm.factory import get_llm_provider
from tenacity import retry, stop_after_attempt, wait_exponential


class CategorizationService:
    def __init__(self) -> None:
        self.provider = get_llm_provider()

    @retry(wait=wait_exponential(multiplier=0.2, min=0.2, max=1), stop=stop_after_attempt(3), reraise=True)
    def _categorize_with_retry(self, transaction: dict) -> dict:
        return self.provider.categorize(transaction)

    def categorize(self, transaction: dict) -> dict:
        try:
            return self._categorize_with_retry(transaction)
        except Exception:
            return {"category": "Other", "confidence": 0.0}

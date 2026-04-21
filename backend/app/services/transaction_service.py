from app.infrastructure.db.repositories.transaction_repository import TransactionRepository
from app.parsers.csv_parser import parse_transactions_csv, parse_transactions_csv_text
from app.services.categorization_service import CategorizationService


class TransactionService:
    def __init__(self) -> None:
        self.repo = TransactionRepository()
        self.categorizer = CategorizationService()

    def process_csv_upload(self, file_storage) -> dict:
        parsed = parse_transactions_csv(file_storage)
        return self._persist_parsed(parsed)

    def process_csv_text_upload(self, csv_text: str) -> dict:
        parsed = parse_transactions_csv_text(csv_text)
        return self._persist_parsed(parsed)

    def _persist_parsed(self, parsed: dict) -> dict:
        inserted = 0
        skipped = 0

        for item in parsed["valid"]:
            if self.repo.exists_duplicate(item):
                skipped += 1
                continue
            category_info = self.categorizer.categorize(item)
            item["category"] = category_info.get("category", "Other")
            item["confidence"] = category_info.get("confidence", 0.0)
            self.repo.insert_one(item)
            inserted += 1

        return {
            "message": "Upload accepted",
            "inserted": inserted,
            "skipped_duplicates": skipped,
            "invalid_rows": parsed["invalid_rows"],
        }

    def get_transactions(self) -> list[dict]:
        return self.repo.find_all()

    def cleanup_invalid_transactions(self) -> dict:
        return self.repo.cleanup_invalid()

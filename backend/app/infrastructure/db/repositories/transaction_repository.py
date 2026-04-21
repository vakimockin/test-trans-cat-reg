import math

from flask import current_app, has_app_context

from app.config.settings import Settings
from app.infrastructure.db.client import get_db


class TransactionRepository:
    @property
    def collection(self):
        if has_app_context():
            db_name = current_app.config["MONGO_DB_NAME"]
        else:
            db_name = Settings().mongo_db_name
        db = get_db(db_name)
        return db["transactions"]

    def insert_one(self, item: dict) -> None:
        self.collection.insert_one(item)

    def find_all(self) -> list[dict]:
        docs = list(self.collection.find({}, {"_id": 0}))
        return [self._sanitize_document(doc) for doc in docs]

    def exists_duplicate(self, item: dict) -> bool:
        query = {
            "date": item["date"],
            "description": item["description"],
            "amount": item["amount"],
            "currency": item["currency"],
        }
        return self.collection.find_one(query) is not None

    def cleanup_invalid(self) -> dict:
        docs = list(self.collection.find({}, {"description": 1, "amount": 1}))
        ids_to_delete = []
        for doc in docs:
            description = str(doc.get("description", "")).strip().lower()
            amount = doc.get("amount")
            invalid_amount = not isinstance(amount, (int, float)) or not math.isfinite(float(amount))
            if description in {"", "nan"} or invalid_amount:
                ids_to_delete.append(doc["_id"])

        deleted_count = 0
        if ids_to_delete:
            result = self.collection.delete_many({"_id": {"$in": ids_to_delete}})
            deleted_count = result.deleted_count

        return {"scanned": len(docs), "deleted": deleted_count}

    def _sanitize_document(self, value):
        if isinstance(value, dict):
            return {key: self._sanitize_document(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self._sanitize_document(item) for item in value]
        if isinstance(value, float) and not math.isfinite(value):
            return None
        return value

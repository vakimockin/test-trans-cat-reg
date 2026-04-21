from datetime import datetime, timezone

from flask import current_app, has_app_context

from app.config.settings import Settings
from app.infrastructure.db.client import get_db


class InsightRepository:
    @property
    def collection(self):
        if has_app_context():
            db_name = current_app.config["MONGO_DB_NAME"]
        else:
            db_name = Settings().mongo_db_name
        db = get_db(db_name)
        return db["insights"]

    def save_executor_result(self, executor_name: str, insights: list[dict]) -> None:
        payload = {
            "executor": executor_name,
            "insights": insights,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self.collection.update_one({"executor": executor_name}, {"$set": payload}, upsert=True)

    def get_all(self) -> list[dict]:
        docs = list(self.collection.find({}, {"_id": 0}))
        return docs

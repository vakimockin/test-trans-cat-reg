import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self) -> None:
        self.app_env = os.getenv("APP_ENV", "dev")
        self.mongo_uri = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
        self.mongo_db_name = os.getenv("MONGO_DB_NAME", "transactions_db")
        self.redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
        self.secret_key = os.getenv("SECRET_KEY", "dev-secret")

    def to_flask_config(self) -> dict:
        return {
            "ENV": self.app_env,
            "SECRET_KEY": self.secret_key,
            "MONGO_URI": self.mongo_uri,
            "MONGO_DB_NAME": self.mongo_db_name,
            "REDIS_URL": self.redis_url,
        }

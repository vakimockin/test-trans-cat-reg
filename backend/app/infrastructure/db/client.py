from flask import Flask
from pymongo import MongoClient

from app.config.settings import Settings

mongo_client: MongoClient | None = None


def init_mongo(app: Flask) -> None:
    global mongo_client
    mongo_client = MongoClient(app.config["MONGO_URI"])


def get_db(db_name: str):
    global mongo_client
    if mongo_client is None:
        settings = Settings()
        mongo_client = MongoClient(settings.mongo_uri)
    return mongo_client[db_name]

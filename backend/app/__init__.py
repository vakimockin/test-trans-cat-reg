from flask import Flask
from flask_cors import CORS
from flasgger import Swagger

from app.api import register_blueprints
from app.config.settings import Settings
from app.infrastructure.db.client import init_mongo


def create_app() -> Flask:
    settings = Settings()
    app = Flask(__name__)
    app.config.from_mapping(settings.to_flask_config())
    CORS(app)
    Swagger(
        app,
        template={
            "swagger": "2.0",
            "info": {
                "title": "Smart Transaction API",
                "description": "API for transaction upload, categorization and insights",
                "version": "1.0.0",
            },
            "basePath": "/",
        },
    )

    init_mongo(app)
    register_blueprints(app)

    return app

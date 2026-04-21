from flask import Blueprint, jsonify
from flasgger import swag_from

from app.services.executor_service import ExecutorService

insights_bp = Blueprint("insights", __name__)


@insights_bp.get("/insights")
@swag_from(
    {
        "tags": ["Executors"],
        "responses": {
            200: {
                "description": "Latest generated insights",
            }
        },
    }
)
def get_insights():
    service = ExecutorService()
    return jsonify(service.get_latest_insights()), 200

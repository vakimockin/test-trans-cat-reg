from flask import Blueprint, jsonify
from flasgger import swag_from

from app.api.responses import error_response
from app.infrastructure.tasks.worker import celery_app

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.get("/jobs/<job_id>")
@swag_from(
    {
        "tags": ["Jobs"],
        "parameters": [{"name": "job_id", "in": "path", "type": "string", "required": True}],
        "responses": {
            200: {
                "description": "Job status",
                "schema": {
                    "type": "object",
                    "properties": {
                        "job_id": {"type": "string"},
                        "status": {"type": "string", "example": "PENDING"},
                        "result": {"type": "object"},
                        "error": {"type": "string"},
                    },
                },
            },
            400: {
                "description": "Invalid job id",
                "schema": {
                    "type": "object",
                    "properties": {
                        "error": {"type": "string"},
                        "details": {"type": "string"},
                    },
                },
            },
        },
    }
)
def get_job_status(job_id: str):
    if not job_id:
        return error_response("job_id is required", 400)

    async_result = celery_app.AsyncResult(job_id)
    payload = {"job_id": job_id, "status": async_result.status}

    if async_result.successful():
        payload["result"] = async_result.result
    elif async_result.failed():
        payload["error"] = str(async_result.result)

    return jsonify(payload), 200

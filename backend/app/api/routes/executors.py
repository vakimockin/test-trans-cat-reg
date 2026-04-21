from flask import Blueprint, jsonify, request
from flasgger import swag_from

from app.api.responses import error_response
from app.infrastructure.executors.registry import get_executor_registry
from app.infrastructure.tasks.worker import run_executor_task

executors_bp = Blueprint("executors", __name__)


@executors_bp.post("/run-executor")
@swag_from(
    {
        "tags": ["Executors"],
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "executor": {"type": "string", "example": "monthly_summary"}
                    },
                    "required": ["executor"],
                },
            }
        ],
        "responses": {
            202: {
                "description": "Executor accepted (async)",
                "schema": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "example": "accepted"},
                        "executor": {"type": "string", "example": "monthly_summary"},
                        "job_id": {"type": "string", "example": "a9954f84-3ef1-41ae-8f95-8f6507439f61"},
                    },
                },
            },
            400: {
                "description": "Invalid request payload",
                "schema": {
                    "type": "object",
                    "properties": {
                        "error": {"type": "string"},
                        "details": {"type": "string"},
                    },
                },
            },
            404: {
                "description": "Unknown executor",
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
def run_executor():
    payload = request.get_json(silent=True) or {}
    name = payload.get("executor")
    if not name:
        return error_response("executor is required", 400)

    registry = get_executor_registry()
    if name not in registry:
        return error_response(f"unknown executor: {name}", 404)

    task = run_executor_task.delay(name)
    return jsonify({"status": "accepted", "executor": name, "job_id": task.id}), 202

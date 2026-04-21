from flask import Blueprint, jsonify, request
from flasgger import swag_from

from app.api.responses import error_response
from app.infrastructure.tasks.worker import upload_csv_task

upload_bp = Blueprint("upload", __name__)


@upload_bp.post("/upload")
@swag_from(
    {
        "tags": ["Transactions"],
        "consumes": ["multipart/form-data"],
        "parameters": [
            {
                "name": "file",
                "in": "formData",
                "type": "file",
                "required": True,
                "description": "CSV file with transaction rows",
            }
        ],
        "responses": {
            202: {
                "description": "Upload accepted (async)",
                "schema": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "example": "accepted"},
                        "job_id": {"type": "string", "example": "9db9d4fd-2d08-432b-a43b-5dbf18c63f55"},
                    },
                },
            },
            400: {
                "description": "Invalid upload request",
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
def upload_transactions():
    file = request.files.get("file")
    if file is None:
        return error_response("CSV file is required", 400)

    try:
        csv_text = file.read().decode("utf-8")
    except Exception as exc:
        return error_response("failed to read CSV file", 400, str(exc))

    task = upload_csv_task.delay(csv_text)
    return jsonify({"status": "accepted", "job_id": task.id}), 202

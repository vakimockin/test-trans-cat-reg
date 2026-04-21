from flask import Blueprint, jsonify
from flasgger import swag_from

from app.api.responses import error_response
from app.services.transaction_service import TransactionService

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.get("/transactions")
@swag_from(
    {
        "tags": ["Transactions"],
        "responses": {
            200: {
                "description": "List stored transactions",
            }
        },
    }
)
def list_transactions():
    service = TransactionService()
    return jsonify(service.get_transactions()), 200


@transactions_bp.delete("/transactions/cleanup-invalid")
@swag_from(
    {
        "tags": ["Transactions"],
        "responses": {
            200: {"description": "Cleanup result"},
            500: {
                "description": "Cleanup failed",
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
def cleanup_invalid_transactions():
    service = TransactionService()
    try:
        result = service.cleanup_invalid_transactions()
        return jsonify(result), 200
    except Exception as exc:
        return error_response("cleanup failed", 500, str(exc))

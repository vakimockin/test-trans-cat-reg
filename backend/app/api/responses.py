from flask import jsonify


def error_response(message: str, status_code: int = 400, details=None):
    payload = {"error": message}
    if details is not None:
        payload["details"] = details
    return jsonify(payload), status_code

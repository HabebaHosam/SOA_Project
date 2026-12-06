from flask import jsonify
from werkzeug.exceptions import HTTPException


def error_response(code, message, status):
    """Build a standard JSON error response matching Ground Rule 3."""
    return jsonify({"error": {"code": code, "message": message}}), status


def register_error_handlers(app):
    """Register global handlers so Flask never returns HTML error pages."""

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        code_map = {
            400: "VALIDATION_ERROR",
            401: "INVALID_CREDENTIALS",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
            409: "CONFLICT",
            503: "SERVICE_UNAVAILABLE",
        }
        code = code_map.get(error.code, "HTTP_ERROR")
        return error_response(code, error.description, error.code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unexpected error in doctor_schedule service")
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "An unexpected error occurred.",
            500,
        )

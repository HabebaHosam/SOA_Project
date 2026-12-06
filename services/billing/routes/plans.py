from flask import Blueprint, current_app, jsonify
from db import get_connection
from errors import error_response

plans_bp = Blueprint("plans", __name__)


def serialize_plan(row):
    """Convert MySQL Decimal fields into JSON-safe floats rounded to 2 decimals."""
    return {
        "plan_code": row["plan_code"],
        "plan_name": row["plan_name"],
        "coverage_percent": round(float(row["coverage_percent"]), 2),
        "max_coverage": round(float(row["max_coverage"]), 2),
    }


@plans_bp.route("/api/billing/plans/<plan_code>", methods=["GET"])
def get_plan(plan_code):
    """Return a single insurance plan by its plan_code."""
    normalized_code = plan_code.strip().upper()
    if not normalized_code or len(normalized_code) > 20:
        return error_response(
            "VALIDATION_ERROR",
            "Invalid plan_code. Must be 1-20 characters.",
            400,
        )

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT plan_code, plan_name, coverage_percent, max_coverage "
            "FROM insurance_plans WHERE plan_code = %s",
            (normalized_code,),
        )
        row = cursor.fetchone()

        if row is None:
            return error_response(
                "NOT_FOUND",
                f"Insurance plan '{normalized_code}' not found",
                404,
            )

        return jsonify(serialize_plan(row)), 200

    except Exception:
        current_app.logger.exception("Database error in get_plan")
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "An internal database error occurred.",
            500,
        )

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

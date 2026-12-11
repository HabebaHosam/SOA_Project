import mysql.connector
from flask import Blueprint, current_app, jsonify, request
from db import get_connection
from errors import error_response
from pricing import ServiceError, calculate_quote, to_money_float

billing_bp = Blueprint("billing", __name__)

INVOICE_COLUMNS = (
    "invoice_id, appointment_id, patient_id, consultation_fee, "
    "loyalty_discount, insurance_covered, booking_fee, total, status, created_at"
)


def parse_positive_int(value, field_name):
    """Parse a positive integer value or return (None, 400 error_response)."""
    if isinstance(value, bool):
        return None, error_response(
            "VALIDATION_ERROR",
            f"Invalid {field_name}. Must be a positive integer.",
            400,
        )
    try:
        parsed = int(value) if isinstance(value, (int, str)) else -1
        if isinstance(value, str) and not value.strip().isdigit():
            raise ValueError
        if parsed <= 0:
            raise ValueError
        return parsed, None
    except ValueError:
        return None, error_response(
            "VALIDATION_ERROR",
            f"Invalid {field_name}. Must be a positive integer.",
            400,
        )


def parse_json_int_fields(required_fields):
    """Validate JSON object body and verify each required field is a positive int."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, error_response(
            "VALIDATION_ERROR",
            "Request body must be a valid JSON object.",
            400,
        )

    parsed = {}
    for field in required_fields:
        value = data.get(field)
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            return None, error_response(
                "VALIDATION_ERROR",
                f"{field} is required and must be a positive integer.",
                400,
            )
        parsed[field] = value

    return parsed, None


def serialize_quote(quote):
    """Format calculated Decimal quote fields as JSON numbers rounded to 2 decimals."""
    return {
        "patient_id": quote["patient_id"],
        "doctor_id": quote["doctor_id"],
        "consultation_fee": to_money_float(quote["consultation_fee"]),
        "loyalty_discount": to_money_float(quote["loyalty_discount"]),
        "insurance_plan": quote["insurance_plan"],
        "insurance_covered": to_money_float(quote["insurance_covered"]),
        "booking_fee": to_money_float(quote["booking_fee"]),
        "total": to_money_float(quote["total"]),
    }


def serialize_invoice(row):
    """Format a MySQL invoice row as JSON-safe types."""
    created_at = row.get("created_at")
    return {
        "invoice_id": row["invoice_id"],
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "consultation_fee": to_money_float(row["consultation_fee"]),
        "loyalty_discount": to_money_float(row["loyalty_discount"]),
        "insurance_covered": to_money_float(row["insurance_covered"]),
        "booking_fee": to_money_float(row["booking_fee"]),
        "total": to_money_float(row["total"]),
        "status": row["status"],
        "created_at": created_at.isoformat() if created_at else None,
    }


def fetch_plan_from_db(cursor, plan_code):
    """Look up an insurance plan row using an existing DB cursor."""
    cursor.execute(
        "SELECT plan_code, coverage_percent, max_coverage "
        "FROM insurance_plans WHERE plan_code = %s",
        (plan_code,),
    )
    return cursor.fetchone()


@billing_bp.route("/api/billing/quote", methods=["POST"])
def get_quote():
    """Calculate and return the itemized price breakdown without saving."""
    fields, err = parse_json_int_fields(("patient_id", "doctor_id"))
    if err:
        return err

    conn = None
    cursor = None
    try:
        def lazy_plan_lookup(plan_code):
            nonlocal conn, cursor
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            return fetch_plan_from_db(cursor, plan_code)

        quote = calculate_quote(
            lazy_plan_lookup, fields["patient_id"], fields["doctor_id"]
        )
        return jsonify(serialize_quote(quote)), 200

    except ServiceError as exc:
        return error_response(exc.code, exc.message, exc.status)

    except Exception:
        current_app.logger.exception("Unexpected error in get_quote")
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


@billing_bp.route("/api/billing/invoices", methods=["POST"])
def create_invoice():
    """Calculate the price breakdown and store a new ISSUED invoice."""
    fields, err = parse_json_int_fields(
        ("appointment_id", "patient_id", "doctor_id")
    )
    if err:
        return err

    appointment_id = fields["appointment_id"]
    patient_id = fields["patient_id"]
    doctor_id = fields["doctor_id"]

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT invoice_id FROM invoices WHERE appointment_id = %s",
            (appointment_id,),
        )
        if cursor.fetchone() is not None:
            return error_response(
                "CONFLICT",
                f"Invoice for appointment {appointment_id} already exists.",
                409,
            )

        quote = calculate_quote(
            lambda code: fetch_plan_from_db(cursor, code),
            patient_id,
            doctor_id,
        )

        cursor.execute(
            "INSERT INTO invoices "
            "(appointment_id, patient_id, consultation_fee, loyalty_discount, "
            "insurance_covered, booking_fee, total, status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, 'ISSUED')",
            (
                appointment_id,
                patient_id,
                quote["consultation_fee"],
                quote["loyalty_discount"],
                quote["insurance_covered"],
                quote["booking_fee"],
                quote["total"],
            ),
        )
        conn.commit()

        cursor.execute(
            f"SELECT {INVOICE_COLUMNS} FROM invoices WHERE invoice_id = %s",
            (cursor.lastrowid,),
        )
        invoice = cursor.fetchone()
        return jsonify(serialize_invoice(invoice)), 201

    except ServiceError as exc:
        return error_response(exc.code, exc.message, exc.status)

    except mysql.connector.IntegrityError as exc:
        if exc.errno == 1062:
            return error_response(
                "CONFLICT",
                f"Invoice for appointment {appointment_id} already exists.",
                409,
            )
        current_app.logger.exception("Database integrity error in create_invoice")
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "An internal database error occurred.",
            500,
        )

    except Exception:
        current_app.logger.exception("Unexpected error in create_invoice")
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


@billing_bp.route("/api/billing/invoices/<appointment_id>", methods=["GET"])
def get_invoice(appointment_id):
    """Retrieve an existing invoice by appointment_id."""
    parsed_id, err = parse_positive_int(appointment_id, "appointment_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            f"SELECT {INVOICE_COLUMNS} FROM invoices WHERE appointment_id = %s",
            (parsed_id,),
        )
        invoice = cursor.fetchone()

        if invoice is None:
            return error_response(
                "NOT_FOUND",
                f"Invoice for appointment {parsed_id} not found.",
                404,
            )

        return jsonify(serialize_invoice(invoice)), 200

    except Exception:
        current_app.logger.exception("Database error in get_invoice")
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


@billing_bp.route("/api/billing/invoices/<appointment_id>/cancel", methods=["PUT"])
def cancel_invoice(appointment_id):
    """Mark an ISSUED invoice as CANCELLED (used by cancel and by booking compensation)."""
    parsed_id, err = parse_positive_int(appointment_id, "appointment_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "UPDATE invoices SET status = 'CANCELLED' "
            "WHERE appointment_id = %s AND status = 'ISSUED'",
            (parsed_id,),
        )
        updated = cursor.rowcount
        conn.commit()

        cursor.execute(
            f"SELECT {INVOICE_COLUMNS} FROM invoices WHERE appointment_id = %s",
            (parsed_id,),
        )
        invoice = cursor.fetchone()

        if invoice is None:
            return error_response(
                "NOT_FOUND",
                f"Invoice for appointment {parsed_id} not found.",
                404,
            )
        if updated <= 0:
            return error_response(
                "INVALID_STATUS",
                f"Invoice for appointment {parsed_id} is already cancelled.",
                409,
            )
        return jsonify(serialize_invoice(invoice)), 200

    except Exception:
        current_app.logger.exception("Database error in cancel_invoice")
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


from decimal import Decimal, ROUND_HALF_UP

from flask import Blueprint, current_app, jsonify, request

from db import get_connection
from errors import error_response
import config


invoices_bp = Blueprint("invoices", __name__)


def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


@invoices_bp.route("/api/billing/invoices", methods=["POST"])
def create_invoice():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR", "A JSON body is required.", 400
        )

    appointment_id = data.get("appointment_id")
    patient_id = data.get("patient_id")
    doctor_id = data.get("doctor_id")

    for field, value in (
        ("appointment_id", appointment_id),
        ("patient_id", patient_id),
        ("doctor_id", doctor_id),
    ):
        if type(value) is not int or value <= 0:
            return error_response(
                "VALIDATION_ERROR",
                f"{field} must be a positive integer.",
                400
            )

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Confirm patient exists and retrieve insurance/loyalty data.
        cursor.execute(
            """
            SELECT patient_id, insurance_plan_code, completed_visits
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )
        patient = cursor.fetchone()

        if patient is None:
            return error_response("NOT_FOUND", "Patient not found.", 404)

        # Retrieve the doctor's consultation fee.
        cursor.execute(
            """
            SELECT consultation_fee
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )
        doctor = cursor.fetchone()

        if doctor is None:
            return error_response("NOT_FOUND", "Doctor not found.", 404)

        # Prevent creating more than one invoice for an appointment.
        cursor.execute(
            "SELECT invoice_id FROM invoices WHERE appointment_id = %s",
            (appointment_id,)
        )
        if cursor.fetchone():
            return error_response(
                "CONFLICT", "An invoice already exists for this appointment.", 409
            )

        consultation_fee = money(doctor["consultation_fee"])

        loyalty_discount = Decimal("0.00")
        if patient["completed_visits"] >= config.LOYALTY_THRESHOLD:
            loyalty_discount = money(
                consultation_fee * Decimal(str(config.LOYALTY_DISCOUNT_RATE))
            )

        insurance_covered = Decimal("0.00")
        plan_code = patient["insurance_plan_code"]

        if plan_code:
            cursor.execute(
                """
                SELECT coverage_percent, max_coverage
                FROM insurance_plans
                WHERE plan_code = %s
                """,
                (plan_code,)
            )
            plan = cursor.fetchone()

            if plan:
                eligible_amount = consultation_fee - loyalty_discount
                percentage_coverage = (
                    eligible_amount *
                    Decimal(str(plan["coverage_percent"])) /
                    Decimal("100")
                )
                insurance_covered = money(
                    min(percentage_coverage, Decimal(str(plan["max_coverage"])))
                )

        booking_fee = money(config.BOOKING_FEE)

        total = money(
            consultation_fee
            - loyalty_discount
            - insurance_covered
            + booking_fee
        )

        cursor.execute(
            """
            INSERT INTO invoices (
                appointment_id,
                patient_id,
                consultation_fee,
                loyalty_discount,
                insurance_covered,
                booking_fee,
                total,
                status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'ISSUED')
            """,
            (
                appointment_id,
                patient_id,
                consultation_fee,
                loyalty_discount,
                insurance_covered,
                booking_fee,
                total
            )
        )

        invoice_id = cursor.lastrowid
        conn.commit()

        return jsonify({
            "invoice_id": invoice_id,
            "appointment_id": appointment_id,
            "patient_id": patient_id,
            "consultation_fee": float(consultation_fee),
            "loyalty_discount": float(loyalty_discount),
            "insurance_covered": float(insurance_covered),
            "booking_fee": float(booking_fee),
            "total": float(total),
            "status": "ISSUED"
        }), 201

    except Exception:
        if conn:
            conn.rollback()

        current_app.logger.exception("Error creating invoice")
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "Could not create invoice.",
            500
        )

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

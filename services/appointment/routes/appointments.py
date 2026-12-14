import datetime
import requests
from flask import Blueprint, jsonify, request, current_app

import config
from db import get_connection


appointments_bp = Blueprint("appointments", __name__)


def error_response(code, message, status):
    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


def get_service_data(response):
    """Return JSON response as a dictionary."""
    try:
        data = response.json()
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def release_slot(slot_id):
    """Compensation helper: release a previously reserved slot."""
    try:
        response = requests.put(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/release",
            timeout=config.REQUEST_TIMEOUT
        )
        if response.status_code not in (200, 204):
            current_app.logger.error(
                "Failed to release slot %s: %s",
                slot_id,
                response.text
            )
            return False
        return True
    except requests.RequestException:
        current_app.logger.exception("Could not release slot %s", slot_id)
        return False


def cancel_invoice(appointment_id):
    """Compensation helper: cancel an invoice Billing may have created
    before timing out. Best effort: any error is ignored."""
    try:
        requests.put(
            f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}/cancel",
            timeout=config.REQUEST_TIMEOUT
        )
    except requests.RequestException:
        current_app.logger.exception(
            "Could not cancel invoice of appointment %s", appointment_id
        )


def serialize_appointment(row):
    """Convert database date/time values into JSON-safe values."""
    for field in ("created_at", "updated_at"):
        if row.get(field):
            row[field] = row[field].isoformat()
    return row


@appointments_bp.route(
    "/api/appointments/book",
    methods=["POST"]
)
def book_appointment():

    # 1. Validate request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "A valid JSON body is required",
            400
        )

    required_fields = [
        "patient_id",
        "doctor_id",
        "slot_id",
        "reason"
    ]

    for field in required_fields:
        if field not in data:
            return error_response(
                "VALIDATION_ERROR",
                f"{field} is required",
                400
            )

    patient_id = data["patient_id"]
    doctor_id = data["doctor_id"]
    slot_id = data["slot_id"]
    reason = data["reason"]

    for field, value in [
        ("patient_id", patient_id),
        ("doctor_id", doctor_id),
        ("slot_id", slot_id)
    ]:
        if type(value) is not int or value <= 0:
            return error_response(
                "VALIDATION_ERROR",
                f"{field} must be a positive integer",
                400
            )

    if not isinstance(reason, str) or not reason.strip():
        return error_response(
            "VALIDATION_ERROR",
            "reason must be a non-empty string",
            400
        )

    reason = reason.strip()

    # 2. Verify patient
    try:
        patient_response = requests.get(
            f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if patient_response.status_code == 404:
            return error_response(
                "NOT_FOUND",
                "Patient not found",
                404
            )

        if patient_response.status_code != 200:
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Patient Service is unavailable",
                503
            )

    except requests.RequestException:
        current_app.logger.exception("Patient Service request failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Patient Service",
            503
        )

    # 3. Retrieve slot and verify doctor
    try:
        slot_response = requests.get(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if slot_response.status_code == 404:
            return error_response(
                "NOT_FOUND",
                "Slot not found",
                404
            )

        if slot_response.status_code != 200:
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Doctor & Schedule Service is unavailable",
                503
            )

        slot = get_service_data(slot_response)

        if slot.get("doctor_id") != doctor_id:
            return error_response(
                "VALIDATION_ERROR",
                "The requested slot does not belong to this doctor",
                400
            )

    except requests.RequestException:
        current_app.logger.exception("Slot lookup failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Doctor & Schedule Service",
            503
        )

    # Retrieve doctor information for the booking response
    try:
        doctor_response = requests.get(
            f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if doctor_response.status_code == 404:
            return error_response(
                "NOT_FOUND",
                "Doctor not found",
                404
            )

        if doctor_response.status_code != 200:
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Could not retrieve doctor information",
                503
            )

        doctor = get_service_data(doctor_response)

    except requests.RequestException:
        current_app.logger.exception("Doctor lookup failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Doctor & Schedule Service",
            503
        )

    # 4. Reserve slot atomically through Doctor & Schedule Service
    try:
        reserve_response = requests.put(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/reserve",
            timeout=config.REQUEST_TIMEOUT
        )

        if reserve_response.status_code == 409:
            return error_response(
                "SLOT_NOT_AVAILABLE",
                "This slot is already booked",
                409
            )

        if reserve_response.status_code == 404:
            return error_response(
                "NOT_FOUND",
                "Slot not found",
                404
            )

        if reserve_response.status_code not in (200, 204):
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Could not reserve the requested slot",
                503
            )

    except requests.RequestException:
        current_app.logger.exception("Slot reservation failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Doctor & Schedule Service",
            503
        )

    # 5. Insert appointment in our database
    conn = None
    cursor = None
    appointment_id = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO appointments
                (patient_id, doctor_id, slot_id, reason, status)
            VALUES (%s, %s, %s, %s, 'CONFIRMED')
            """,
            (patient_id, doctor_id, slot_id, reason)
        )

        appointment_id = cursor.lastrowid
        conn.commit()

    except Exception:
        if conn:
            conn.rollback()

        current_app.logger.exception(
            "Failed to insert appointment"
        )

        # Undo the slot reservation if appointment insertion fails
        release_slot(slot_id)

        return error_response(
            "INTERNAL_SERVER_ERROR",
            "Could not save the appointment",
            500
        )

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    # 6. Create invoice through Billing Service
    try:
        billing_response = requests.post(
            f"{config.BILLING_SERVICE_URL}/api/billing/invoices",
            json={
                "appointment_id": appointment_id,
                "patient_id": patient_id,
                "doctor_id": doctor_id
            },
            timeout=config.REQUEST_TIMEOUT
        )

        if billing_response.status_code != 201:
            raise RuntimeError(
                f"Billing returned HTTP {billing_response.status_code}"
            )

        invoice_data = get_service_data(billing_response)

        # Support either a direct invoice object or {"invoice": {...}}
        invoice = invoice_data.get("invoice", invoice_data)

    except (requests.RequestException, RuntimeError):
        current_app.logger.exception(
            "Billing failed for appointment %s",
            appointment_id
        )

        # Compensation: Billing may have created the invoice before it timed
        # out, so cancel it first (best effort), then release the slot and
        # cancel the appointment.
        cancel_invoice(appointment_id)
        release_slot(slot_id)

        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE appointments
                SET status = 'CANCELLED'
                WHERE appointment_id = %s
                """,
                (appointment_id,)
            )

            conn.commit()

        except Exception:
            if conn:
                conn.rollback()

            current_app.logger.exception(
                "Could not cancel appointment during compensation"
            )

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing failed. The booking was cancelled.",
            503
        )

    # 7. Send confirmation notification
    # If this fails, the booking still succeeds (notification = "FAILED").
    notification_status = "SENT"

    try:
        notification_response = requests.post(
            f"{config.NOTIFICATION_SERVICE_URL}/api/notifications/send",
            json={
                "appointment_id": appointment_id,
                "type": "CONFIRMED"
            },
            timeout=config.REQUEST_TIMEOUT
        )

        if notification_response.status_code != 201:
            notification_status = "FAILED"

    except requests.RequestException:
        current_app.logger.exception(
            "Notification failed for appointment %s",
            appointment_id
        )
        notification_status = "FAILED"

    # 8. Return booking response
    return jsonify({
        "appointment_id": appointment_id,
        "status": "CONFIRMED",
        "doctor": {
            "doctor_id": doctor_id,
            "name": doctor.get("name"),
            "room": doctor.get("room")
        },
        "slot": {
            "slot_id": slot_id,
            "slot_date": slot.get("slot_date"),
            "start_time": slot.get("start_time")
        },
        "invoice": {
            "total": invoice.get("total"),
            "insurance_covered": invoice.get("insurance_covered"),
            "booking_fee": invoice.get("booking_fee")
        },
        "notification": notification_status
    }), 201


@appointments_bp.route(
    "/api/appointments/<int:appointment_id>",
    methods=["GET"]
)
def get_appointment(appointment_id):

    if appointment_id <= 0:
        return error_response(
            "VALIDATION_ERROR",
            "appointment_id must be a positive integer",
            400
        )

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT appointment_id, patient_id, doctor_id, slot_id,
                   reason, status, created_at, updated_at
            FROM appointments
            WHERE appointment_id = %s
            """,
            (appointment_id,)
        )

        appointment = cursor.fetchone()

        if appointment is None:
            return error_response(
                "NOT_FOUND",
                "Appointment not found",
                404
            )

        serialize_appointment(appointment)

        return jsonify(appointment), 200

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@appointments_bp.route(
    "/api/appointments",
    methods=["GET"]
)
def get_appointments():
    doctor_id = request.args.get("doctor_id")
    if doctor_id is not None:
        return get_doctor_appointments_by_date(doctor_id, request.args.get("date"))

    patient_id = request.args.get("patient_id")

    if patient_id is None:
        return error_response(
            "VALIDATION_ERROR",
            "patient_id or doctor_id is required",
            400
        )

    try:
        patient_id = int(patient_id)

        if patient_id <= 0:
            raise ValueError

    except ValueError:
        return error_response(
            "VALIDATION_ERROR",
            "patient_id must be a positive integer",
            400
        )

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT appointment_id, patient_id, doctor_id, slot_id,
                   reason, status, created_at, updated_at
            FROM appointments
            WHERE patient_id = %s
            ORDER BY created_at DESC, appointment_id DESC
            """,
            (patient_id,)
        )

        appointments = cursor.fetchall()

        for appointment in appointments:
            serialize_appointment(appointment)

        return jsonify({
            "patient_id": patient_id,
            "appointments": appointments,
            "count": len(appointments)
        }), 200

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_doctor_appointments_by_date(raw_doctor_id, raw_date):
    """F1 Doctor Dashboard: return a doctor's appointments on a given date with patient names."""
    try:
        doctor_id = int(raw_doctor_id)
        if doctor_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return error_response(
            "VALIDATION_ERROR",
            "doctor_id must be a positive integer",
            400
        )

    if not raw_date or not raw_date.strip():
        return error_response(
            "VALIDATION_ERROR",
            "date is required (YYYY-MM-DD)",
            400
        )
    target_date = raw_date.strip()
    try:
        datetime.date.fromisoformat(target_date)
    except ValueError:
        return error_response(
            "VALIDATION_ERROR",
            "Invalid date format. Expected YYYY-MM-DD",
            400
        )

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT appointment_id, patient_id, doctor_id, slot_id,
                   reason, status, created_at, updated_at
            FROM appointments
            WHERE doctor_id = %s
            ORDER BY appointment_id ASC
            """,
            (doctor_id,)
        )
        rows = cursor.fetchall()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    patient_names = {}
    matching = []

    for row in rows:
        try:
            slot_resp = requests.get(
                f"{config.DOCTOR_SERVICE_URL}/api/slots/{row['slot_id']}",
                timeout=config.REQUEST_TIMEOUT,
            )
        except requests.RequestException:
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Doctor & Schedule service is unavailable",
                503,
            )

        if slot_resp.status_code >= 500:
            return error_response(
                "SERVICE_UNAVAILABLE",
                "Doctor & Schedule service is unavailable",
                503,
            )
        if slot_resp.status_code != 200:
            continue

        slot_data = get_service_data(slot_resp)
        if slot_data.get("slot_date") != target_date:
            continue

        pid = row["patient_id"]
        if pid not in patient_names:
            try:
                pat_resp = requests.get(
                    f"{config.PATIENT_SERVICE_URL}/api/patients/{pid}",
                    timeout=config.REQUEST_TIMEOUT,
                )
            except requests.RequestException:
                return error_response(
                    "SERVICE_UNAVAILABLE",
                    "Patient service is unavailable",
                    503,
                )

            if pat_resp.status_code >= 500:
                return error_response(
                    "SERVICE_UNAVAILABLE",
                    "Patient service is unavailable",
                    503,
                )
            pat_data = get_service_data(pat_resp) if pat_resp.status_code == 200 else {}
            patient_names[pid] = pat_data.get("name", f"Patient #{pid}")

        serialize_appointment(row)
        row["slot_date"] = slot_data.get("slot_date")
        row["start_time"] = slot_data.get("start_time")
        row["patient_name"] = patient_names[pid]
        matching.append(row)

    matching.sort(key=lambda item: (item.get("start_time") or "", item["appointment_id"]))

    return jsonify({
        "doctor_id": doctor_id,
        "date": target_date,
        "appointments": matching,
        "count": len(matching),
    }), 200

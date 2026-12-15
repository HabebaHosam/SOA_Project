import datetime
import requests
from flask import Blueprint, current_app, jsonify, request

import config
from db import get_connection
from errors import error_response


appointments_bp = Blueprint("appointments", __name__)

APPOINTMENT_COLUMNS = (
    "appointment_id, patient_id, doctor_id, slot_id, "
    "reason, status, created_at, updated_at"
)


def parse_positive_int(value, field_name):
    """Parse a positive integer path/query parameter or return a 400 error."""
    if isinstance(value, bool):
        return None, error_response(
            "VALIDATION_ERROR",
            f"{field_name} must be a positive integer",
            400,
        )
    try:
        if isinstance(value, str) and not value.strip().isdigit():
            raise ValueError
        parsed = int(value)
        if parsed <= 0:
            raise ValueError
        return parsed, None
    except (TypeError, ValueError):
        return None, error_response(
            "VALIDATION_ERROR",
            f"{field_name} must be a positive integer",
            400,
        )


def get_service_data(response):
    """Return JSON response as a dictionary, or None if invalid."""
    try:
        data = response.json()
        return data if isinstance(data, dict) else None
    except ValueError:
        return None


def fetch_json_resource(url, service_label, not_found_message):
    """GET a JSON dict from another service with standardized 404/503 handling."""
    try:
        response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.RequestException:
        current_app.logger.exception("%s request failed: %s", service_label, url)
        return None, error_response(
            "SERVICE_UNAVAILABLE",
            f"Could not contact {service_label}",
            503,
        )

    if response.status_code == 404:
        return None, error_response("NOT_FOUND", not_found_message, 404)

    if response.status_code != 200:
        return None, error_response(
            "SERVICE_UNAVAILABLE",
            f"{service_label} is unavailable",
            503,
        )

    data = get_service_data(response)
    if data is None:
        return None, error_response(
            "SERVICE_UNAVAILABLE",
            f"{service_label} returned an invalid response",
            503,
        )
    return data, None


def serialize_appointment(row):
    """Convert database date/time values into JSON-safe values."""
    for field in ("created_at", "updated_at"):
        if row.get(field) and hasattr(row[field], "isoformat"):
            row[field] = row[field].isoformat()
    return row


def fetch_appointment(cursor, appointment_id):
    """Retrieve one appointment row by ID using an existing cursor."""
    cursor.execute(
        f"SELECT {APPOINTMENT_COLUMNS} FROM appointments WHERE appointment_id = %s",
        (appointment_id,),
    )
    return cursor.fetchone()


def transition_appointment_status(appointment_id, expected_status, new_status, action_verb):
    """Atomically move an appointment from expected_status to new_status."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        appointment = fetch_appointment(cursor, appointment_id)
        if appointment is None:
            return None, error_response("NOT_FOUND", "Appointment not found", 404)

        if appointment["status"] != expected_status:
            return None, error_response(
                "INVALID_STATUS",
                f"Cannot {action_verb} appointment with status '{appointment['status']}'",
                409,
            )

        cursor.execute(
            "UPDATE appointments SET status = %s "
            "WHERE appointment_id = %s AND status = %s",
            (new_status, appointment_id, expected_status),
        )
        updated = cursor.rowcount
        conn.commit()

        if updated == 0:
            latest = fetch_appointment(cursor, appointment_id)
            if latest is None:
                return None, error_response("NOT_FOUND", "Appointment not found", 404)
            return None, error_response(
                "INVALID_STATUS",
                f"Cannot {action_verb} appointment with status '{latest['status']}'",
                409,
            )

        appointment["status"] = new_status
        return appointment, None

    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception(
            "Database error transitioning appointment %s to %s",
            appointment_id,
            new_status,
        )
        return None, error_response(
            "INTERNAL_SERVER_ERROR",
            f"Could not {action_verb} the appointment",
            500,
        )

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def revert_appointment_status(appointment_id, current_status, target_status="CONFIRMED"):
    """Best-effort compensation helper to restore appointment status on failure."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE appointments SET status = %s "
            "WHERE appointment_id = %s AND status = %s",
            (target_status, appointment_id, current_status),
        )
        conn.commit()
    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception(
            "Could not revert appointment %s from %s to %s",
            appointment_id,
            current_status,
            target_status,
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def reload_appointment(appointment_id, fallback_appointment):
    """Fetch fresh appointment row for response, falling back to in-memory data."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        latest = fetch_appointment(cursor, appointment_id)
        if latest is not None:
            return serialize_appointment(latest)
    except Exception:
        current_app.logger.exception(
            "Could not reload appointment %s after update", appointment_id
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return serialize_appointment(dict(fallback_appointment))


def _put_slot_action(slot_id, action):
    """Call Doctor & Schedule Service to reserve or release a slot."""
    try:
        response = requests.put(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/{action}",
            timeout=config.REQUEST_TIMEOUT,
        )
        if response.status_code not in (200, 204):
            current_app.logger.error(
                "Failed to %s slot %s: HTTP %s %s",
                action,
                slot_id,
                response.status_code,
                response.text,
            )
            return False
        return True
    except requests.RequestException:
        current_app.logger.exception("Could not %s slot %s", action, slot_id)
        return False


def release_slot(slot_id):
    """Release a reserved slot via Doctor & Schedule Service."""
    return _put_slot_action(slot_id, "release")


def reserve_slot(slot_id):
    """Re-reserve a slot during cancellation compensation."""
    return _put_slot_action(slot_id, "reserve")


def cancel_invoice(appointment_id):
    """Cancel an appointment's invoice via Billing Service."""
    try:
        response = requests.put(
            f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}/cancel",
            timeout=config.REQUEST_TIMEOUT,
        )
        if response.status_code not in (200, 204):
            current_app.logger.error(
                "Failed to cancel invoice for appointment %s: HTTP %s %s",
                appointment_id,
                response.status_code,
                response.text,
            )
            return False
        return True
    except requests.RequestException:
        current_app.logger.exception(
            "Could not cancel invoice of appointment %s", appointment_id
        )
        return False


def increment_patient_visits(patient_id):
    """Increment completed_visits via Patient Service."""
    try:
        response = requests.put(
            f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}/visits",
            timeout=config.REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            return True, None
        if response.status_code == 404:
            return False, error_response("NOT_FOUND", "Patient not found", 404)
        current_app.logger.error(
            "Failed to increment visits for patient %s: HTTP %s %s",
            patient_id,
            response.status_code,
            response.text,
        )
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Patient Service is unavailable. Could not complete appointment.",
            503,
        )
    except requests.RequestException:
        current_app.logger.exception(
            "Could not increment visits for patient %s", patient_id
        )
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Patient Service. Could not complete appointment.",
            503,
        )


def send_notification(appointment_id, notification_type):
    """Send a notification; returns 'SENT' or 'FAILED' without failing caller."""
    try:
        response = requests.post(
            f"{config.NOTIFICATION_SERVICE_URL}/api/notifications/send",
            json={"appointment_id": appointment_id, "type": notification_type},
            timeout=config.REQUEST_TIMEOUT,
        )
        if response.status_code == 201:
            return "SENT"
        current_app.logger.error(
            "Notification (%s) failed for appointment %s: HTTP %s %s",
            notification_type,
            appointment_id,
            response.status_code,
            response.text,
        )
    except requests.RequestException:
        current_app.logger.exception(
            "Notification (%s) failed for appointment %s",
            notification_type,
            appointment_id,
        )
    return "FAILED"


@appointments_bp.route("/api/appointments/book", methods=["POST"])
def book_appointment():
    """Book a slot, create an appointment + invoice, and notify (with compensation)."""
    # 1. Validate request body
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "A valid JSON body is required",
            400,
        )

    for field in ("patient_id", "doctor_id", "slot_id", "reason"):
        if field not in data:
            return error_response("VALIDATION_ERROR", f"{field} is required", 400)

    patient_id = data["patient_id"]
    doctor_id = data["doctor_id"]
    slot_id = data["slot_id"]
    reason = data["reason"]

    for field, value in (
        ("patient_id", patient_id),
        ("doctor_id", doctor_id),
        ("slot_id", slot_id),
    ):
        if type(value) is not int or value <= 0:
            return error_response(
                "VALIDATION_ERROR",
                f"{field} must be a positive integer",
                400,
            )

    if not isinstance(reason, str) or not reason.strip():
        return error_response(
            "VALIDATION_ERROR",
            "reason must be a non-empty string",
            400,
        )

    reason = reason.strip()
    if len(reason) > 255:
        return error_response(
            "VALIDATION_ERROR",
            "reason must be at most 255 characters",
            400,
        )

    # 2. Verify patient
    _, patient_err = fetch_json_resource(
        f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
        "Patient Service",
        "Patient not found",
    )
    if patient_err:
        return patient_err

    # 3. Retrieve slot and verify doctor
    slot, slot_err = fetch_json_resource(
        f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
        "Doctor & Schedule Service",
        "Slot not found",
    )
    if slot_err:
        return slot_err

    if slot.get("doctor_id") != doctor_id:
        return error_response(
            "VALIDATION_ERROR",
            "The requested slot does not belong to this doctor",
            400,
        )

    # Retrieve doctor information for the booking response
    doctor, doctor_err = fetch_json_resource(
        f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
        "Doctor & Schedule Service",
        "Doctor not found",
    )
    if doctor_err:
        return doctor_err

    # 4. Reserve slot atomically through Doctor & Schedule Service
    try:
        reserve_response = requests.put(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/reserve",
            timeout=config.REQUEST_TIMEOUT,
        )
        if reserve_response.status_code == 409:
            return error_response(
                "SLOT_NOT_AVAILABLE", "This slot is already booked", 409
            )
        if reserve_response.status_code == 404:
            return error_response("NOT_FOUND", "Slot not found", 404)
        if reserve_response.status_code not in (200, 204):
            return error_response(
                "SERVICE_UNAVAILABLE", "Could not reserve the requested slot", 503
            )
    except requests.RequestException:
        current_app.logger.exception("Slot reservation failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not contact Doctor & Schedule Service",
            503,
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
            (patient_id, doctor_id, slot_id, reason),
        )
        appointment_id = cursor.lastrowid
        conn.commit()
    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception("Failed to insert appointment")
        release_slot(slot_id)
        return error_response(
            "INTERNAL_SERVER_ERROR", "Could not save the appointment", 500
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
                "doctor_id": doctor_id,
            },
            timeout=config.REQUEST_TIMEOUT,
        )
        if billing_response.status_code != 201:
            raise RuntimeError(f"Billing returned HTTP {billing_response.status_code}")

        invoice_data = get_service_data(billing_response)
        if invoice_data is None:
            raise RuntimeError("Invalid JSON response from Billing Service")
        invoice = invoice_data.get("invoice", invoice_data)
        if not isinstance(invoice, dict):
            raise RuntimeError("Invalid invoice payload from Billing Service")

    except (requests.RequestException, RuntimeError):
        current_app.logger.exception(
            "Billing failed for appointment %s", appointment_id
        )
        # Compensation: cancel any invoice Billing may have created before timing out,
        # release the reserved slot, and mark the appointment CANCELLED.
        cancel_invoice(appointment_id)
        release_slot(slot_id)
        revert_appointment_status(appointment_id, "CONFIRMED", "CANCELLED")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing failed. The booking was cancelled.",
            503,
        )

    # 7. Send confirmation notification (non-critical: booking still succeeds if FAILED)
    notification_status = send_notification(appointment_id, "CONFIRMED")

    # 8. Return booking response
    return jsonify({
        "appointment_id": appointment_id,
        "status": "CONFIRMED",
        "doctor": {
            "doctor_id": doctor_id,
            "name": doctor.get("name"),
            "room": doctor.get("room"),
        },
        "slot": {
            "slot_id": slot_id,
            "slot_date": slot.get("slot_date"),
            "start_time": slot.get("start_time"),
        },
        "invoice": {
            "total": invoice.get("total"),
            "insurance_covered": invoice.get("insurance_covered"),
            "booking_fee": invoice.get("booking_fee"),
        },
        "notification": notification_status,
    }), 201


@appointments_bp.route("/api/appointments/<appointment_id>/cancel", methods=["PUT"])
def cancel_appointment(appointment_id):
    """Cancel a CONFIRMED appointment, release its slot, cancel invoice, and notify."""
    parsed_id, err = parse_positive_int(appointment_id, "appointment_id")
    if err:
        return err

    # 1 & 2. Load appointment (404 / 409 INVALID_STATUS) and set status to CANCELLED.
    appointment, err = transition_appointment_status(
        parsed_id, "CONFIRMED", "CANCELLED", "cancel"
    )
    if err:
        return err

    slot_id = appointment["slot_id"]

    # 3. Release slot in Doctor & Schedule Service.
    if not release_slot(slot_id):
        revert_appointment_status(parsed_id, "CANCELLED", "CONFIRMED")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Doctor & Schedule Service is unavailable. Cancellation was not completed.",
            503,
        )

    # 4. Cancel invoice in Billing Service (re-reserve slot if Billing fails).
    if not cancel_invoice(parsed_id):
        reserve_slot(slot_id)
        revert_appointment_status(parsed_id, "CANCELLED", "CONFIRMED")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing Service is unavailable. Cancellation was not completed.",
            503,
        )

    # 5. Send CANCELLED notification (non-critical: cancellation still succeeds).
    notification_status = send_notification(parsed_id, "CANCELLED")

    # 6. Return updated appointment.
    updated = reload_appointment(parsed_id, appointment)
    updated["notification"] = notification_status
    return jsonify(updated), 200


@appointments_bp.route("/api/appointments/<appointment_id>/complete", methods=["PUT"])
def complete_appointment(appointment_id):
    """Mark a CONFIRMED appointment COMPLETED, increment patient visits, and notify."""
    parsed_id, err = parse_positive_int(appointment_id, "appointment_id")
    if err:
        return err

    # 1 & 2. Load appointment (404 / 409 INVALID_STATUS) and set status to COMPLETED.
    appointment, err = transition_appointment_status(
        parsed_id, "CONFIRMED", "COMPLETED", "complete"
    )
    if err:
        return err

    # 3. Increment patient's completed_visits via Patient Service.
    ok, visit_err = increment_patient_visits(appointment["patient_id"])
    if not ok:
        revert_appointment_status(parsed_id, "COMPLETED", "CONFIRMED")
        return visit_err

    # 4. Send COMPLETED notification (non-critical: completion still succeeds).
    notification_status = send_notification(parsed_id, "COMPLETED")

    # 5. Return HTTP 200 with updated appointment.
    updated = reload_appointment(parsed_id, appointment)
    updated["notification"] = notification_status
    return jsonify(updated), 200


@appointments_bp.route("/api/appointments/<appointment_id>/reschedule", methods=["PUT"])
def reschedule_appointment(appointment_id):
    """F2 (bonus): Move a CONFIRMED appointment to another slot of the same doctor."""
    parsed_id, err = parse_positive_int(appointment_id, "appointment_id")
    if err:
        return err

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "new_slot_id" not in data:
        return error_response("VALIDATION_ERROR", "new_slot_id is required", 400)

    new_slot_id, err = parse_positive_int(data["new_slot_id"], "new_slot_id")
    if err:
        return err

    # 1. Load appointment and verify CONFIRMED status.
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        appointment = fetch_appointment(cursor, parsed_id)
    except Exception:
        current_app.logger.exception("Error loading appointment %s for reschedule", parsed_id)
        return error_response("INTERNAL_SERVER_ERROR", "Could not load appointment", 500)
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if appointment is None:
        return error_response("NOT_FOUND", "Appointment not found", 404)

    if appointment["status"] != "CONFIRMED":
        return error_response(
            "INVALID_STATUS",
            f"Cannot reschedule appointment with status '{appointment['status']}'",
            409,
        )

    old_slot_id = appointment["slot_id"]
    if new_slot_id == old_slot_id:
        return error_response(
            "VALIDATION_ERROR",
            "new_slot_id must be different from the current slot_id",
            400,
        )

    # 2. Verify new slot exists and belongs to the same doctor.
    new_slot, slot_err = fetch_json_resource(
        f"{config.DOCTOR_SERVICE_URL}/api/slots/{new_slot_id}",
        "Doctor & Schedule Service",
        "New slot not found",
    )
    if slot_err:
        return slot_err

    if new_slot.get("doctor_id") != appointment["doctor_id"]:
        return error_response(
            "VALIDATION_ERROR",
            "New slot must belong to the same doctor",
            400,
        )

    # 3. Reserve the new slot first.
    try:
        reserve_response = requests.put(
            f"{config.DOCTOR_SERVICE_URL}/api/slots/{new_slot_id}/reserve",
            timeout=config.REQUEST_TIMEOUT,
        )
        if reserve_response.status_code == 409:
            return error_response(
                "SLOT_NOT_AVAILABLE", "The requested new slot is already booked", 409
            )
        if reserve_response.status_code == 404:
            return error_response("NOT_FOUND", "New slot not found", 404)
        if reserve_response.status_code not in (200, 204):
            return error_response(
                "SERVICE_UNAVAILABLE", "Could not reserve the new slot", 503
            )
    except requests.RequestException:
        current_app.logger.exception("Could not reserve new slot %s", new_slot_id)
        return error_response(
            "SERVICE_UNAVAILABLE", "Could not contact Doctor & Schedule Service", 503
        )

    # 4. Release the old slot; compensate new slot if releasing old slot fails.
    if not release_slot(old_slot_id):
        release_slot(new_slot_id)
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Doctor & Schedule Service failed to release the old slot. Reschedule cancelled.",
            503,
        )

    # 5. Update slot_id on the appointment atomically; compensate slots on failure.
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE appointments SET slot_id = %s "
            "WHERE appointment_id = %s AND status = 'CONFIRMED' AND slot_id = %s",
            (new_slot_id, parsed_id, old_slot_id),
        )
        updated = cursor.rowcount
        conn.commit()
    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception("Failed updating slot_id for appointment %s", parsed_id)
        release_slot(new_slot_id)
        reserve_slot(old_slot_id)
        return error_response(
            "INTERNAL_SERVER_ERROR", "Could not update appointment slot", 500
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if updated == 0:
        release_slot(new_slot_id)
        reserve_slot(old_slot_id)
        return error_response(
            "INVALID_STATUS",
            "Appointment is no longer CONFIRMED or was modified concurrently",
            409,
        )

    # 6. Notify patient with RESCHEDULED (non-critical).
    notification_status = send_notification(parsed_id, "RESCHEDULED")

    appointment["slot_id"] = new_slot_id
    result = reload_appointment(parsed_id, appointment)
    result["slot"] = {
        "slot_id": new_slot_id,
        "slot_date": new_slot.get("slot_date"),
        "start_time": new_slot.get("start_time"),
    }
    result["notification"] = notification_status
    return jsonify(result), 200


@appointments_bp.route("/api/appointments/<int:appointment_id>", methods=["GET"])
def get_appointment(appointment_id):
    """Retrieve a single appointment by ID."""
    if appointment_id <= 0:
        return error_response(
            "VALIDATION_ERROR",
            "appointment_id must be a positive integer",
            400,
        )

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        appointment = fetch_appointment(cursor, appointment_id)
        if appointment is None:
            return error_response("NOT_FOUND", "Appointment not found", 404)
        serialize_appointment(appointment)
        return jsonify(appointment), 200
    except Exception:
        current_app.logger.exception("Error retrieving appointment %s", appointment_id)
        return error_response(
            "INTERNAL_SERVER_ERROR", "Could not retrieve appointment", 500
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def _list_doctor_appointments_by_date(doctor_id, date_str):
    """F1: Return a doctor's appointments on a given YYYY-MM-DD date."""
    if not date_str or len(date_str) != 10:
        return error_response(
            "VALIDATION_ERROR",
            "date is required in YYYY-MM-DD format when doctor_id is provided",
            400,
        )
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        return error_response(
            "VALIDATION_ERROR",
            "Invalid date format. Expected YYYY-MM-DD",
            400,
        )

    _, doctor_err = fetch_json_resource(
        f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
        "Doctor & Schedule Service",
        "Doctor not found",
    )
    if doctor_err:
        return doctor_err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            f"""
            SELECT {APPOINTMENT_COLUMNS}
            FROM appointments
            WHERE doctor_id = %s
            ORDER BY appointment_id ASC
            """,
            (doctor_id,),
        )
        rows = cursor.fetchall()
    except Exception:
        current_app.logger.exception(
            "Error retrieving appointments for doctor %s", doctor_id
        )
        return error_response(
            "INTERNAL_SERVER_ERROR", "Could not retrieve appointments", 500
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    slots_cache = {}
    patients_cache = {}
    filtered = []

    for row in rows:
        slot_id = row["slot_id"]
        if slot_id not in slots_cache:
            slot_data, slot_err = fetch_json_resource(
                f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
                "Doctor & Schedule Service",
                f"Slot {slot_id} not found",
            )
            if slot_err:
                return slot_err
            slots_cache[slot_id] = slot_data

        slot = slots_cache[slot_id]
        if slot.get("slot_date") != date_str:
            continue

        patient_id = row["patient_id"]
        if patient_id not in patients_cache:
            patient_data, patient_err = fetch_json_resource(
                f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
                "Patient Service",
                f"Patient {patient_id} not found",
            )
            if patient_err:
                return patient_err
            patients_cache[patient_id] = patient_data

        serialize_appointment(row)
        row["slot_date"] = slot.get("slot_date")
        row["start_time"] = slot.get("start_time")
        row["patient_name"] = patients_cache[patient_id].get("name")
        filtered.append(row)

    filtered.sort(key=lambda item: (item.get("start_time") or "", item["appointment_id"]))

    return jsonify({
        "doctor_id": doctor_id,
        "date": date_str,
        "appointments": filtered,
        "count": len(filtered),
    }), 200


@appointments_bp.route("/api/appointments", methods=["GET"])
def list_appointments():
    """List appointments by patient_id (newest first) or by doctor_id + date (F1)."""
    raw_doctor_id = request.args.get("doctor_id")
    raw_patient_id = request.args.get("patient_id")

    if raw_doctor_id is not None:
        doctor_id, err = parse_positive_int(raw_doctor_id, "doctor_id")
        if err:
            return err
        date_str = request.args.get("date", "").strip()
        return _list_doctor_appointments_by_date(doctor_id, date_str)

    if raw_patient_id is None:
        return error_response(
            "VALIDATION_ERROR", "patient_id or doctor_id is required", 400
        )

    patient_id, err = parse_positive_int(raw_patient_id, "patient_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            f"""
            SELECT {APPOINTMENT_COLUMNS}
            FROM appointments
            WHERE patient_id = %s
            ORDER BY created_at DESC, appointment_id DESC
            """,
            (patient_id,),
        )
        appointments = cursor.fetchall()
        for appointment in appointments:
            serialize_appointment(appointment)

        return jsonify({
            "patient_id": patient_id,
            "appointments": appointments,
            "count": len(appointments),
        }), 200
    except Exception:
        current_app.logger.exception(
            "Error retrieving appointments for patient %s", patient_id
        )
        return error_response(
            "INTERNAL_SERVER_ERROR", "Could not retrieve appointments", 500
        )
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

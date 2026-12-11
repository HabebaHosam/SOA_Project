import mysql.connector
import requests
from flask import Blueprint, jsonify, request

import config
from db import get_connection
from errors import error_response

notifications_bp = Blueprint("notifications", __name__)

VALID_TYPES = {"CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED"}


class ServiceError(Exception):
    """A problem while calling another service or reading its reply."""

    def __init__(self, code, message, status):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def fetch(url, what):
    """GET another service (timeout=3). Down -> 503, missing -> 404."""
    try:
        resp = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ServiceError("SERVICE_UNAVAILABLE", f"{what} service is unavailable", 503)
    if resp.status_code == 404:
        raise ServiceError("NOT_FOUND", f"{what} not found", 404)
    if resp.status_code != 200:
        raise ServiceError("SERVICE_UNAVAILABLE", f"{what} service returned an error", 503)
    try:
        return resp.json()
    except ValueError:
        raise ServiceError("SERVICE_UNAVAILABLE", f"{what} service returned an invalid reply", 503)


def build_messages(ntype, appointment_id, patient, doctor, slot, total):
    """Return (subject, body, email_text, sms_text) for one notification."""
    first_name = patient["name"].split()[0]
    when = f'{slot["slot_date"]} at {slot["start_time"]}'
    short_when = f'{slot["slot_date"]} {slot["start_time"]}'
    clinic = config.CLINIC_NAME
    word = ntype.lower()

    subject = f"[{clinic}] Appointment #{appointment_id} {word}"

    if ntype == "CONFIRMED":
        body = (f"Dear {first_name}, your appointment with {doctor['name']} is on {when}, "
                f"room {doctor['room']}. Amount due: {total:.2f} EGP.")
        sms = f"{clinic}: Appt #{appointment_id} confirmed {short_when}. Pay {total:.2f} EGP."
    elif ntype == "CANCELLED":
        body = (f"Dear {first_name}, your appointment with {doctor['name']} on {when} "
                f"has been cancelled.")
        sms = f"{clinic}: Appt #{appointment_id} cancelled {short_when}."
    elif ntype == "COMPLETED":
        body = (f"Dear {first_name}, your visit with {doctor['name']} on {when} "
                f"is completed. Thank you for choosing {clinic}.")
        sms = f"{clinic}: Appt #{appointment_id} completed. Thank you!"
    else:  # RESCHEDULED
        body = (f"Dear {first_name}, your appointment with {doctor['name']} has been "
                f"rescheduled to {when}, room {doctor['room']}.")
        sms = f"{clinic}: Appt #{appointment_id} rescheduled to {short_when}."

    email_text = f"Subject: {subject}\nBody: {body}"
    return subject, body, email_text, sms


@notifications_bp.route("/api/notifications/send", methods=["POST"])
def send_notification():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error_response("VALIDATION_ERROR", "Request body must be JSON.", 400)

    appointment_id = data.get("appointment_id")
    ntype = data.get("type")

    if (not isinstance(appointment_id, int) or isinstance(appointment_id, bool)
            or appointment_id <= 0):
        return error_response("VALIDATION_ERROR",
                              "appointment_id must be a positive integer.", 400)
    if ntype not in VALID_TYPES:
        return error_response(
            "VALIDATION_ERROR",
            "type must be one of: " + ", ".join(sorted(VALID_TYPES)) + ".", 400)

    try:
        # 1. Appointment -> patient_id, doctor_id, slot_id
        appt = fetch(f"{config.APPOINTMENT_SERVICE_URL}/api/appointments/{appointment_id}",
                     "Appointment")
        # 2. Patient -> name, email, phone
        patient = fetch(f"{config.PATIENT_SERVICE_URL}/api/patients/{appt['patient_id']}",
                        "Patient")
        # 3. Doctor & Schedule twice: doctor (name, room) and slot (date, time)
        doctor = fetch(f"{config.DOCTOR_SERVICE_URL}/api/doctors/{appt['doctor_id']}",
                       "Doctor")
        slot = fetch(f"{config.DOCTOR_SERVICE_URL}/api/slots/{appt['slot_id']}", "Slot")
        # 4. Billing only for CONFIRMED -> invoice total
        total = 0.0
        if ntype == "CONFIRMED":
            invoice = fetch(f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}",
                            "Invoice")
            total = float(invoice["total"])
    except ServiceError as e:
        return error_response(e.code, e.message, e.status)
    except (KeyError, TypeError):
        return error_response("SERVICE_UNAVAILABLE",
                              "A service returned an unexpected reply.", 503)

    subject, body, email_text, sms_text = build_messages(
        ntype, appointment_id, patient, doctor, slot, total)

    # 5. "Send" (print to the console) and log 2 rows
    print(f"EMAIL TO: {patient['email']}")
    print(f"Subject: {subject}")
    print(f"Body: {body}")
    print(f"SMS TO: {patient['phone']} | {sms_text}", flush=True)

    sql = ("INSERT INTO notification_log "
           "(appointment_id, patient_id, channel, type, message) "
           "VALUES (%s, %s, %s, %s, %s)")
    try:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (appointment_id, appt["patient_id"], "EMAIL", ntype, email_text))
            cursor.execute(sql, (appointment_id, appt["patient_id"], "SMS", ntype, sms_text))
            conn.commit()
            cursor.close()
        finally:
            conn.close()
    except mysql.connector.Error:
        return error_response("SERVICE_UNAVAILABLE", "Database is unavailable.", 503)

    return jsonify({"logged": 2}), 201


@notifications_bp.route("/api/notifications", methods=["GET"])
def list_notifications():
    raw = request.args.get("patient_id")
    try:
        patient_id = int(raw)
        if patient_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return error_response("VALIDATION_ERROR",
                              "patient_id is required and must be a positive integer.", 400)

    sql = ("SELECT notification_id, appointment_id, patient_id, channel, type, message, sent_at "
           "FROM notification_log WHERE patient_id = %s "
           "ORDER BY sent_at DESC, notification_id DESC")
    try:
        conn = get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, (patient_id,))
            rows = cursor.fetchall()
            cursor.close()
        finally:
            conn.close()
    except mysql.connector.Error:
        return error_response("SERVICE_UNAVAILABLE", "Database is unavailable.", 503)

    for row in rows:
        row["sent_at"] = row["sent_at"].strftime("%Y-%m-%d %H:%M")
    return jsonify(rows), 200
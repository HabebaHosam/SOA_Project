import re
import mysql.connector
import requests
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

import config
from db import get_connection
from errors import error_response

patients_bp = Blueprint("patients", __name__)

PHONE_PATTERN = re.compile(r"^01\d{9}$")
PATIENT_PROFILE_COLUMNS = (
    "patient_id, name, email, phone, insurance_plan_code, completed_visits"
)


def serialize_patient(row):
    """Return a JSON-safe patient profile without password_hash."""
    return {
        "patient_id": row["patient_id"],
        "name": row["name"],
        "email": row["email"],
        "phone": row["phone"],
        "insurance_plan_code": row["insurance_plan_code"],
        "completed_visits": row["completed_visits"],
    }


def parse_json_body():
    """Parse request JSON body and validate that it is a JSON object."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, error_response(
            "VALIDATION_ERROR",
            "Request body must be a valid JSON object.",
            400,
        )
    return data, None


def validate_positive_int(value, field_name):
    """Parse a positive integer path parameter or return a 400 response."""
    try:
        parsed = int(value)
        if parsed <= 0:
            raise ValueError
        return parsed, None
    except ValueError:
        return None, error_response(
            "VALIDATION_ERROR",
            f"Invalid {field_name}. Must be a positive integer.",
            400,
        )


def validate_registration_payload(data):
    """Validate and normalize patient registration fields."""
    raw_name = data.get("name")
    if not isinstance(raw_name, str) or not raw_name.strip():
        return None, error_response(
            "VALIDATION_ERROR",
            "Name is required and must be a non-empty string.",
            400,
        )
    name = raw_name.strip()
    if len(name) > 100:
        return None, error_response(
            "VALIDATION_ERROR",
            "Name must be at most 100 characters.",
            400,
        )

    raw_email = data.get("email")
    if not isinstance(raw_email, str) or not raw_email.strip():
        return None, error_response(
            "VALIDATION_ERROR",
            "Email is required.",
            400,
        )
    email = raw_email.strip().lower()
    email_parts = email.split("@")
    if (
        len(email) > 100
        or len(email_parts) != 2
        or not email_parts[0]
        or not email_parts[1]
        or any(ch.isspace() for ch in email)
    ):
        return None, error_response(
            "VALIDATION_ERROR",
            "Email must be a valid email address containing '@'.",
            400,
        )

    raw_phone = data.get("phone")
    if not isinstance(raw_phone, str) or not PHONE_PATTERN.match(raw_phone.strip()):
        return None, error_response(
            "VALIDATION_ERROR",
            "Phone must be 11 digits starting with 01.",
            400,
        )
    phone = raw_phone.strip()

    password = data.get("password")
    if not isinstance(password, str) or len(password) < 6:
        return None, error_response(
            "VALIDATION_ERROR",
            "Password must be at least 6 characters.",
            400,
        )

    raw_plan = data.get("insurance_plan_code")
    if raw_plan is None:
        plan_code = None
    elif not isinstance(raw_plan, str):
        return None, error_response(
            "VALIDATION_ERROR",
            "insurance_plan_code must be a string or null.",
            400,
        )
    else:
        normalized_plan = raw_plan.strip().upper()
        if not normalized_plan:
            plan_code = None
        elif len(normalized_plan) > 20:
            return None, error_response(
                "VALIDATION_ERROR",
                "insurance_plan_code must be at most 20 characters.",
                400,
            )
        else:
            plan_code = normalized_plan

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "password": password,
        "insurance_plan_code": plan_code,
    }, None


def verify_insurance_plan(plan_code):
    """Check insurance plan existence via the Billing Service REST API."""
    if plan_code is None:
        return None

    url = f"{config.BILLING_SERVICE_URL}/api/billing/plans/{plan_code}"
    try:
        response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.RequestException:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing service is currently unavailable.",
            503,
        )

    if response.status_code in (400, 404):
        return error_response(
            "VALIDATION_ERROR",
            f"Insurance plan '{plan_code}' does not exist.",
            400,
        )

    if response.status_code != 200:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing service failed to verify insurance plan.",
            503,
        )

    return None


@patients_bp.route("/api/patients/register", methods=["POST"])
def register_patient():
    """Register a new patient with a Werkzeug-hashed password."""
    data, err = parse_json_body()
    if err:
        return err

    cleaned, err = validate_registration_payload(data)
    if err:
        return err

    plan_err = verify_insurance_plan(cleaned["insurance_plan_code"])
    if plan_err:
        return plan_err

    password_hash = generate_password_hash(cleaned["password"])

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT patient_id FROM patients WHERE email = %s",
            (cleaned["email"],),
        )
        if cursor.fetchone() is not None:
            return error_response(
                "EMAIL_EXISTS",
                f"Email '{cleaned['email']}' is already registered.",
                409,
            )

        cursor.execute(
            "INSERT INTO patients (name, email, phone, password_hash, insurance_plan_code) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                cleaned["name"],
                cleaned["email"],
                cleaned["phone"],
                password_hash,
                cleaned["insurance_plan_code"],
            ),
        )
        conn.commit()
        new_id = cursor.lastrowid

        cursor.execute(
            f"SELECT {PATIENT_PROFILE_COLUMNS} FROM patients WHERE patient_id = %s",
            (new_id,),
        )
        patient = cursor.fetchone()
        return jsonify(serialize_patient(patient)), 201

    except mysql.connector.IntegrityError as exc:
        if conn:
            conn.rollback()
        if exc.errno == 1062:
            return error_response(
                "EMAIL_EXISTS",
                f"Email '{cleaned['email']}' is already registered.",
                409,
            )
        current_app.logger.exception("Database integrity error in register_patient")
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "An internal database error occurred.",
            500,
        )

    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception("Database error in register_patient")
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


@patients_bp.route("/api/patients/login", methods=["POST"])
def login_patient():
    """Authenticate a patient by email and password."""
    data, err = parse_json_body()
    if err:
        return err

    raw_email = data.get("email")
    password = data.get("password")

    if not isinstance(raw_email, str) or not raw_email.strip():
        return error_response("VALIDATION_ERROR", "Email is required.", 400)
    if not isinstance(password, str) or not password:
        return error_response("VALIDATION_ERROR", "Password is required.", 400)

    email = raw_email.strip().lower()

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT patient_id, name, password_hash FROM patients WHERE email = %s",
            (email,),
        )
        row = cursor.fetchone()

        if row is None or not check_password_hash(row["password_hash"], password):
            return error_response(
                "INVALID_CREDENTIALS",
                "Invalid email or password.",
                401,
            )

        return jsonify({
            "patient_id": row["patient_id"],
            "name": row["name"],
        }), 200

    except Exception:
        current_app.logger.exception("Database error in patient service")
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


@patients_bp.route("/api/patients/<patient_id>", methods=["GET"])
def get_patient(patient_id):
    """Retrieve a patient's profile without password_hash."""
    patient_id, err = validate_positive_int(patient_id, "patient_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            f"SELECT {PATIENT_PROFILE_COLUMNS} FROM patients WHERE patient_id = %s",
            (patient_id,),
        )
        patient = cursor.fetchone()

        if patient is None:
            return error_response("NOT_FOUND", f"Patient {patient_id} not found", 404)

        return jsonify(serialize_patient(patient)), 200

    except Exception:
        current_app.logger.exception("Database error in patient service")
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


@patients_bp.route("/api/patients/<patient_id>/appointments", methods=["GET"])
def get_patient_appointments(patient_id):
    """Retrieve a patient's profile along with their appointments from Appointment Service."""
    patient_id, err = validate_positive_int(patient_id, "patient_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            f"SELECT {PATIENT_PROFILE_COLUMNS} FROM patients WHERE patient_id = %s",
            (patient_id,),
        )
        patient = cursor.fetchone()

        if patient is None:
            return error_response("NOT_FOUND", f"Patient {patient_id} not found", 404)

    except Exception:
        current_app.logger.exception("Database error in get_patient_appointments")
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

    try:
        response = requests.get(
            f"{config.APPOINTMENT_SERVICE_URL}/api/appointments",
            params={"patient_id": patient_id},
            timeout=config.REQUEST_TIMEOUT,
        )
    except requests.RequestException:
        current_app.logger.exception(
            "Appointment service unavailable for patient %s", patient_id
        )
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service is unavailable.",
            503,
        )

    if response.status_code != 200:
        return error_response(
            "SERVICE_UNAVAILABLE",
            f"Appointment service returned HTTP {response.status_code}.",
            503,
        )

    try:
        payload = response.json()
    except ValueError:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service returned invalid JSON.",
            503,
        )

    if isinstance(payload, dict) and isinstance(payload.get("appointments"), list):
        appointments = payload["appointments"]
    elif isinstance(payload, list):
        appointments = payload
    else:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service returned an unexpected payload.",
            503,
        )

    result = serialize_patient(patient)
    result["appointments"] = appointments
    return jsonify(result), 200


@patients_bp.route("/api/patients/<patient_id>/visits", methods=["PUT"])
def increment_patient_visits(patient_id):
    """Atomically increment completed_visits by 1 (called by Appointment Service)."""
    patient_id, err = validate_positive_int(patient_id, "patient_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "UPDATE patients SET completed_visits = completed_visits + 1 "
            "WHERE patient_id = %s",
            (patient_id,),
        )
        updated = cursor.rowcount
        conn.commit()

        if updated <= 0:
            return error_response("NOT_FOUND", f"Patient {patient_id} not found", 404)

        cursor.execute(
            f"SELECT {PATIENT_PROFILE_COLUMNS} FROM patients WHERE patient_id = %s",
            (patient_id,),
        )
        patient = cursor.fetchone()
        return jsonify(serialize_patient(patient)), 200

    except Exception:
        if conn:
            conn.rollback()
        current_app.logger.exception("Database error in increment_patient_visits")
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

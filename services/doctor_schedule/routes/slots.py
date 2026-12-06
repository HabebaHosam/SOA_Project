import datetime
from flask import Blueprint, current_app, jsonify, request
from db import get_connection
from errors import error_response

slots_bp = Blueprint("slots", __name__)


def serialize_slot(slot):
    """Convert DATE and TIME MySQL types to JSON-safe strings."""
    slot["slot_date"] = slot["slot_date"].isoformat()
    slot["start_time"] = (datetime.datetime.min + slot["start_time"]).strftime("%H:%M")
    return slot


def validate_positive_int(value, name):
    """Return (int_value, None) or (None, error_response)."""
    try:
        parsed = int(value)
        if parsed <= 0:
            raise ValueError
        return parsed, None
    except ValueError:
        return None, error_response(
            "VALIDATION_ERROR",
            f"Invalid {name}. Must be a positive integer.",
            400,
        )


# GET /api/doctors/<doctor_id>/slots
# Returns AVAILABLE slots for a doctor, sorted by date and time.
# Optional query parameter: ?date=YYYY-MM-DD
@slots_bp.route("/api/doctors/<doctor_id>/slots", methods=["GET"])
def get_doctor_slots(doctor_id):
    doctor_id, err = validate_positive_int(doctor_id, "doctor_id")
    if err:
        return err

    date_filter = request.args.get("date")
    if date_filter:
        try:
            datetime.date.fromisoformat(date_filter)
        except ValueError:
            return error_response(
                "VALIDATION_ERROR",
                "Invalid date format. Expected YYYY-MM-DD.",
                400,
            )

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT doctor_id FROM doctors WHERE doctor_id = %s",
            (doctor_id,),
        )
        if cursor.fetchone() is None:
            return error_response("NOT_FOUND", f"Doctor {doctor_id} not found", 404)

        if date_filter:
            cursor.execute(
                "SELECT slot_id, doctor_id, slot_date, start_time, status "
                "FROM slots "
                "WHERE doctor_id = %s AND status = 'AVAILABLE' AND slot_date = %s "
                "ORDER BY slot_date, start_time",
                (doctor_id, date_filter),
            )
        else:
            cursor.execute(
                "SELECT slot_id, doctor_id, slot_date, start_time, status "
                "FROM slots "
                "WHERE doctor_id = %s AND status = 'AVAILABLE' "
                "ORDER BY slot_date, start_time",
                (doctor_id,),
            )

        slots = [serialize_slot(s) for s in cursor.fetchall()]
        return jsonify({"slots": slots}), 200

    except Exception:
        current_app.logger.exception("Database error in doctor_schedule slots route")
        return error_response("INTERNAL_SERVER_ERROR", "An internal database error occurred.", 500)

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# GET /api/slots/<slot_id>
# Returns a single slot with its status
@slots_bp.route("/api/slots/<slot_id>", methods=["GET"])
def get_slot(slot_id):
    slot_id, err = validate_positive_int(slot_id, "slot_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT slot_id, doctor_id, slot_date, start_time, status "
            "FROM slots WHERE slot_id = %s",
            (slot_id,),
        )
        slot = cursor.fetchone()

        if slot is None:
            return error_response("NOT_FOUND", f"Slot {slot_id} not found", 404)

        return jsonify(serialize_slot(slot)), 200

    except Exception:
        current_app.logger.exception("Database error in doctor_schedule slots route")
        return error_response("INTERNAL_SERVER_ERROR", "An internal database error occurred.", 500)

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# PUT /api/slots/<slot_id>/reserve
# Atomically marks an AVAILABLE slot as BOOKED
@slots_bp.route("/api/slots/<slot_id>/reserve", methods=["PUT"])
def reserve_slot(slot_id):
    slot_id, err = validate_positive_int(slot_id, "slot_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "UPDATE slots SET status = 'BOOKED' "
            "WHERE slot_id = %s AND status = 'AVAILABLE'",
            (slot_id,),
        )
        updated = cursor.rowcount
        conn.commit()

        if updated <= 0:
            cursor.execute(
                "SELECT slot_id FROM slots WHERE slot_id = %s",
                (slot_id,),
            )
            if cursor.fetchone() is None:
                return error_response("NOT_FOUND", f"Slot {slot_id} not found", 404)
            return error_response(
                "SLOT_NOT_AVAILABLE",
                f"Slot {slot_id} is already booked",
                409,
            )

        cursor.execute(
            "SELECT slot_id, doctor_id, slot_date, start_time, status "
            "FROM slots WHERE slot_id = %s",
            (slot_id,),
        )
        slot = cursor.fetchone()
        return jsonify(serialize_slot(slot)), 200

    except Exception:
        current_app.logger.exception("Database error in doctor_schedule slots route")
        return error_response("INTERNAL_SERVER_ERROR", "An internal database error occurred.", 500)

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# PUT /api/slots/<slot_id>/release
# Atomically marks a BOOKED slot as AVAILABLE
@slots_bp.route("/api/slots/<slot_id>/release", methods=["PUT"])
def release_slot(slot_id):
    slot_id, err = validate_positive_int(slot_id, "slot_id")
    if err:
        return err

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "UPDATE slots SET status = 'AVAILABLE' "
            "WHERE slot_id = %s AND status = 'BOOKED'",
            (slot_id,),
        )
        updated = cursor.rowcount
        conn.commit()

        if updated <= 0:
            cursor.execute(
                "SELECT slot_id FROM slots WHERE slot_id = %s",
                (slot_id,),
            )
            if cursor.fetchone() is None:
                return error_response("NOT_FOUND", f"Slot {slot_id} not found", 404)
            return error_response(
                "INVALID_STATUS",
                f"Slot {slot_id} is already available",
                409,
            )

        cursor.execute(
            "SELECT slot_id, doctor_id, slot_date, start_time, status "
            "FROM slots WHERE slot_id = %s",
            (slot_id,),
        )
        slot = cursor.fetchone()
        return jsonify(serialize_slot(slot)), 200

    except Exception:
        current_app.logger.exception("Database error in doctor_schedule slots route")
        return error_response("INTERNAL_SERVER_ERROR", "An internal database error occurred.", 500)

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

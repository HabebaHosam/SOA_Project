from decimal import Decimal, ROUND_HALF_UP
import requests
import config

TWO_DECIMALS = Decimal("0.01")


class ServiceError(Exception):
    """Domain or upstream service error mapped directly to a JSON error response."""

    def __init__(self, code, message, status):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def quantize_money(value):
    """Round a numeric value to 2 decimal places using Decimal."""
    return Decimal(str(value)).quantize(TWO_DECIMALS, rounding=ROUND_HALF_UP)


def to_money_float(value):
    """Convert a Decimal or numeric value to a 2-decimal float for JSON."""
    return round(float(quantize_money(value)), 2)


def fetch_resource(url, resource_label, resource_id):
    """Fetch a JSON resource from another service with timeout=3 and error mapping."""
    try:
        response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        raise ServiceError(
            "SERVICE_UNAVAILABLE",
            f"{resource_label} service is unavailable.",
            503,
        ) from exc

    if response.status_code == 404:
        raise ServiceError(
            "NOT_FOUND",
            f"{resource_label} {resource_id} not found.",
            404,
        )

    if response.status_code != 200:
        raise ServiceError(
            "SERVICE_UNAVAILABLE",
            f"{resource_label} service returned HTTP {response.status_code}.",
            503,
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise ServiceError(
            "SERVICE_UNAVAILABLE",
            f"{resource_label} service returned invalid JSON.",
            503,
        ) from exc

    if not isinstance(data, dict):
        raise ServiceError(
            "SERVICE_UNAVAILABLE",
            f"{resource_label} service returned an unexpected payload.",
            503,
        )

    return data


def calculate_quote(plan_lookup, patient_id, doctor_id):
    """Calculate consultation fee, loyalty discount, insurance coverage, and total."""
    doctor = fetch_resource(
        f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
        "Doctor",
        doctor_id,
    )
    patient = fetch_resource(
        f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
        "Patient",
        patient_id,
    )

    if "consultation_fee" not in doctor:
        raise ServiceError(
            "SERVICE_UNAVAILABLE",
            "Doctor service response is missing consultation_fee.",
            503,
        )

    fee = quantize_money(doctor["consultation_fee"])
    completed_visits = int(patient.get("completed_visits") or 0)

    if completed_visits >= config.LOYALTY_THRESHOLD:
        loyalty_discount = quantize_money(
            fee * Decimal(str(config.LOYALTY_DISCOUNT_RATE))
        )
    else:
        loyalty_discount = Decimal("0.00")

    after_discount = fee - loyalty_discount

    plan_code = patient.get("insurance_plan_code")
    insurance_covered = Decimal("0.00")

    if plan_code:
        plan = plan_lookup(plan_code)
        if plan is not None:
            coverage_percent = Decimal(str(plan["coverage_percent"]))
            max_coverage = quantize_money(plan["max_coverage"])
            raw_coverage = quantize_money(
                after_discount * coverage_percent / Decimal("100")
            )
            insurance_covered = min(raw_coverage, max_coverage)

    booking_fee = quantize_money(config.BOOKING_FEE)
    total = quantize_money(after_discount - insurance_covered + booking_fee)

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "consultation_fee": fee,
        "loyalty_discount": loyalty_discount,
        "insurance_plan": plan_code,
        "insurance_covered": insurance_covered,
        "booking_fee": booking_fee,
        "total": total,
    }

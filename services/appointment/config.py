# Team configuration
T = 10

CLINIC_NAME = f"MediBook-{T}" if T is not None else "MediBook-T"

BOOKING_FEE = 20 + T if T is not None else None

LOYALTY_THRESHOLD = (
    3 + (T % 3) if T is not None else None
)

# Appointment Service
SERVICE_NAME = "appointment"
SERVICE_PORT = 5001

# Database configuration
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "clinic_system"
DB_USER = "clinic_user"
DB_PASSWORD = "Password123*"

# Service URLs (127.0.0.1 avoids Windows IPv6 ::1 lookup delay)
DOCTOR_SERVICE_URL = "http://127.0.0.1:5002"
BILLING_SERVICE_URL = "http://127.0.0.1:5003"
PATIENT_SERVICE_URL = "http://127.0.0.1:5004"
NOTIFICATION_SERVICE_URL = "http://127.0.0.1:5005"

REQUEST_TIMEOUT = 15

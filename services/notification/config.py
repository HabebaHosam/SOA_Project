
T = 10
CLINIC_NAME = f"MediBook-{T}"

SERVICE_NAME = "notification"
SERVICE_PORT = 5005

# db config.
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "clinic_system"
DB_USER = "clinic_user"
DB_PASSWORD = "Password123*"

# other service URLs (127.0.0.1 avoids Windows IPv6 ::1 lookup delay)
APPOINTMENT_SERVICE_URL = "http://127.0.0.1:5001"
DOCTOR_SERVICE_URL = "http://127.0.0.1:5002"
BILLING_SERVICE_URL = "http://127.0.0.1:5003"
PATIENT_SERVICE_URL = "http://127.0.0.1:5004"

REQUEST_TIMEOUT = 3
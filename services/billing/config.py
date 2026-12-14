# Team configuration
T = 10

CLINIC_NAME = f"MediBook-{T}"
BOOKING_FEE = 20 + T
LOYALTY_THRESHOLD = 3 + (T % 3)
LOYALTY_DISCOUNT_RATE = 0.10

# Billing Service
SERVICE_NAME = "billing"
SERVICE_PORT = 5003

# Database configuration
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "clinic_system"
DB_USER = "clinic_user"
DB_PASSWORD = "Password123*"

# Other service URLs (127.0.0.1 avoids Windows IPv6 ::1 lookup delay)
APPOINTMENT_SERVICE_URL = "http://127.0.0.1:5001"
DOCTOR_SERVICE_URL = "http://127.0.0.1:5002"
PATIENT_SERVICE_URL = "http://127.0.0.1:5004"
NOTIFICATION_SERVICE_URL = "http://127.0.0.1:5005"

REQUEST_TIMEOUT = 3

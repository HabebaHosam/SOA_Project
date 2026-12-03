# Team configuration
T = 10

CLINIC_NAME = f"MediBook-{T}"

# Patient Service
SERVICE_NAME = "patient"
SERVICE_PORT = 5004

# Database configuration
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "clinic_system"
DB_USER = "clinic_user"
DB_PASSWORD = "Password123*"

# Other service URLs
APPOINTMENT_SERVICE_URL = "http://localhost:5001"
DOCTOR_SERVICE_URL = "http://localhost:5002"
BILLING_SERVICE_URL = "http://localhost:5003"
NOTIFICATION_SERVICE_URL = "http://localhost:5005"

REQUEST_TIMEOUT = 3

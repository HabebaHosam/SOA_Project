# MediBook — Clinic Appointment System


<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Java-JDK%2011%2B-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white" alt="Java">
  <img src="https://img.shields.io/badge/Flask-Microservices-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Apache%20Tomcat-10.x-F8DC75?style=for-the-badge&logo=apachetomcat&logoColor=black" alt="Tomcat">
</p>



<div align="center">
  <h3>A Service-Oriented Architecture (SOA) Clinic Appointment &amp; Billing System</h3>
  <p>Built for <strong>IS434 — Service-Oriented Architecture</strong></p>
</div>

---

## 📌 Overview

**MediBook** is a clinic appointment management system designed using the principles of **Service-Oriented Architecture (SOA)**.

It provides patients with a centralized platform to manage their clinic visits, from registration and doctor discovery to appointment booking, billing, and notifications.

### Key Features

- 👤 **Patient Management:** Register, log in, and manage patient profiles.
- 🩺 **Doctor Discovery:** Browse doctors and explore their available schedules.
- 📅 **Appointment Management:** Book, cancel, complete, and reschedule appointments.
- 💳 **Billing & Insurance:** View itemized pricing, loyalty discounts, and insurance coverage.
- 🔔 **Notifications:** Receive booking and cancellation notifications.
- 🔐 **Secure Authentication:** Password hashing and controlled access to patient information.

---

## 🏗️ System Architecture

MediBook consists of **five independent Python Flask microservices**, a **Java JSP/Servlet web application** acting as the user interface and API gateway, and a shared **MySQL 8.0 database**.

Each microservice owns and accesses only its designated database tables. Communication between services takes place exclusively through REST APIs using JSON.

### Architecture Diagram

```Text
                             +---------------------------+
                             |      Patient Browser      |
                             +-------------+-------------+
                                           |
                                           v
                             +---------------------------+
                             |      Web Application      |
                             |   JSP + Jakarta Servlets  |
                             |       Tomcat :8080        |
                             +-------------+-------------+
                                           |
         +-----------------+---------------+---------------+-----------------+
         |                 |               |               |                 |
         v                 v               v               v                 v
  +-------------+   +-------------+   +----------+   +----------+   +-------------+
  | Appointment |   |   Doctor &  |   | Patient  |   | Billing  |   |Notification |
  |   Service   |   |   Schedule  |   | Service  |   | Service  |   |   Service   |
  |    :5001    |   |    :5002    |   |  :5004   |   |  :5003   |   |    :5005    |
  | Orchestrator|   +------+------+   +----+-----+   +----+-----+   +------+------+
  +------+------+          |               |              |                |
         |                 |               |              |                |
         +-----------------+---------------+--------------+----------------+
                                           |
                                           v
                             +---------------------------+
                             |         MySQL 8.0         |
                             |      clinic_system        |
                             |          :3306            |
                             +---------------------------+
```

### Architecture Principles

| Principle             | Implementation                                                   |
| --------------------- | ---------------------------------------------------------------- |
| Service Independence  | Each service has its own Flask application and responsibilities. |
| Data Ownership        | Each service accesses only its assigned database tables.         |
| Service Communication | REST APIs with JSON responses.                                   |
| Fault Tolerance       | HTTP timeouts and standardized error handling.                   |
| Concurrency Safety    | Atomic SQL updates prevent double booking.                       |
| Centralized Access    | JSP/Servlet application acts as the UI and API gateway.          |

---

## ⚙️ Technologies & Components

| Component                 | Technology                                          |   Port | Owned Database Tables         |
| ------------------------- | --------------------------------------------------- | -----: | ----------------------------- |
| Web Application           | Java JSP, Jakarta Servlets, Tomcat 10.x, HttpClient | `8080` | —                             |
| Appointment Service       | Python 3.8+, Flask                                  | `5001` | `appointments`                |
| Doctor & Schedule Service | Python 3.8+, Flask, MySQL                           | `5002` | `doctors`, `slots`            |
| Billing Service           | Python 3.8+, Flask, MySQL                           | `5003` | `insurance_plans`, `invoices` |
| Patient Service           | Python 3.8+, Flask, MySQL, Werkzeug                 | `5004` | `patients`                    |
| Notification Service      | Python 3.8+, Flask, MySQL                           | `5005` | `notification_log`            |
| Database                  | MySQL 8.0                                           | `3306` | All 7 tables                  |

---

## 📂 Repository Structure

```text
SOA_Project/
│
├── README.md
│
├── database/
│   ├── schema.sql
│   └── sample_data.sql
│
├── services/
│   │
│   ├── appointment/
│   │   ├── app.py
│   │   └── config.py
│   │
│   ├── doctor_schedule/
│   │   ├── app.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── requirements.txt
│   │   └── routes/
│   │       ├── doctors.py
│   │       └── slots.py
│   │
│   ├── billing/
│   │
│   ├── patient/
│   │
│   └── notification/
│
├── webapp/
│   └── Java JSP / Servlet Application
│
└── postman/
    └── Postman Collection & Error-Case Tests
```

---

## 🚀 Getting Started

Follow these steps to set up and run MediBook locally.

### Prerequisites

Make sure the following tools are installed:

| Requirement   | Version        |
| ------------- | -------------- |
| Python        | 3.8+           |
| MySQL         | 8.0            |
| Java JDK      | 11+            |
| Apache Tomcat | 10.x           |
| Postman       | Latest version |

### 1. Clone the Repository

```bash
git clone https://github.com/Marria-m/SOA_Project.git
cd SOA_Project
```

### 2. Set Up the Database

Open MySQL Workbench or the MySQL command-line client.

Execute the SQL scripts in the following order:

```sql
SOURCE database/schema.sql;
SOURCE database/sample_data.sql;
```

This will:

- Create the `clinic_system` database.
- Create all seven database tables.
- Insert initial doctor, schedule, and insurance plan records.
- Create the limited `clinic_user` database account.

### 3. Configure the Microservices

Before running the services, verify the configuration in each service's `config.py`.

Make sure the following settings are correct:

- Team number (`10`).
- Database host and port.
- Database name (`clinic_system`).
- Database username and password.

### 4. Install Dependencies and Run Services

Each microservice runs independently in its own terminal.

Example — Doctor & Schedule Service:

```bash
cd services/doctor_schedule

pip install -r requirements.txt

python app.py
```

Repeat the process for the remaining services:

| Service           | Directory                  |   Port |
| ----------------- | -------------------------- | -----: |
| Appointment       | `services/appointment`     | `5001` |
| Doctor & Schedule | `services/doctor_schedule` | `5002` |
| Billing           | `services/billing`         | `5003` |
| Patient           | `services/patient`         | `5004` |
| Notification      | `services/notification`    | `5005` |

**Important:** Run all five services simultaneously using separate terminals.

### 5. Run the Web Application

1. Open the `webapp` project in your Java IDE.
2. Configure the Apache Tomcat 10.x server.
3. Verify the REST API service URLs.
4. Build and deploy the application.
5. Start Tomcat.

The web application should be accessible at:

```text
http://localhost:8080
```

---

## 🔌 API Conventions & Ground Rules

All services follow shared API conventions to ensure consistent communication and predictable behavior.

### 1. REST Communication

- Services communicate exclusively through REST APIs.
- JSON is used for request and response bodies.
- Cross-service HTTP requests must use a timeout of **3 seconds**.
- Services must never query another service's database tables directly.

### 2. Standard Error Response

All `4xx` and `5xx` responses follow this JSON structure:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable description"
  }
}
```

### 3. Data Formatting

| Data Type       | Required Format               |
| --------------- | ----------------------------- |
| Monetary Values | Two decimal places (`150.00`) |
| Dates           | `YYYY-MM-DD`                  |
| Times           | `HH:MM`                       |
| Response Format | JSON                          |

### 4. Database Ownership

Each service is responsible for querying and modifying only its own tables.

Cross-service information must be retrieved through the relevant service's REST API.

### 5. Concurrency Safety

Slot reservations must use atomic SQL updates to prevent multiple patients from booking the same slot.

Example:

```sql
UPDATE slots
SET status = 'RESERVED'
WHERE slot_id = %s
  AND status = 'AVAILABLE';
```

The application must check the affected row count (`rowcount`) to determine whether the reservation succeeded.

---

## 🗺️ Project Roadmap

MediBook is developed across three implementation phases.

### Phase 1 — Foundations

- [x] Database schema and sample data
- [x] Doctor & Schedule Service
- [ ] Patient Service (registration, login, profile, and visits)
- [ ] Billing Service (insurance plan lookup)
- [ ] Health endpoints for all five services
- [ ] JSP pages: Register, Login, Index, and Slots

### Phase 2 — Booking

- [ ] Billing quote and invoice generation
- [ ] Appointment booking orchestration
- [ ] Notification Service implementation
- [ ] JSP pages: Book and Confirmation
- [ ] Postman collection and error-case tests

### Phase 3 — Full System

- [ ] Appointment cancellation and completion
- [ ] Failure compensation and HTTP 503 handling
- [ ] My Appointments and Error pages
- [ ] Doctor Dashboard (F1)
- [ ] Appointment Rescheduling (F2)

---


<h2 align="center">👥 Meet Our Team</h2>

<p align="center">
  The people behind <strong>MediBook</strong>
  <br>
  Six students collaborating on a Service-Oriented Architecture project.
</p>

<table align="center">
  <tr>
    <td align="center" width="33%">
      <a href="https://github.com/HabebaHosam">
        <img src="https://github.com/HabebaHosam.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Habeba Hossam">
        <br><br>
        <strong>Habeba Hossam</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/bassant2005">
        <img src="https://github.com/bassant2005.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Bassant Tarek">
        <br><br>
        <strong>Bassant Tarek</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/Marria-m">
        <img src="https://github.com/Marria-m.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Mariam Ehab">
        <br><br>
        <strong>Mariam Ehab</strong>
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://github.com/RahmaBahgat">
        <img src="https://github.com/RahmaBahgat.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Rahma Bahgat">
        <br><br>
        <strong>Rahma Bahgat</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/rawdaraafat">
        <img src="https://github.com/rawdaraafat.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Rawda Raafat">
      <br><br>
        <strong>Rawda Raafat</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/Doha-yasser">
        <img src="https://github.com/Doha-yasser.png"
             width="110"
             height="110"
             style="border-radius: 50%;"
             alt="Doha Yasser">
        <br><br>
        <strong>Doha Yasser</strong>
      </a>
    </td>
  </tr>
</table>

<p align="center">
  <sub>Built with collaboration, creativity, and code.</sub>
</p>

---


<div align="center">
  <h3>MediBook — Making Clinic Visits Simpler.</h3>
  <p><sub>IS434 — Service-Oriented Architecture Project</sub></p>
</div>


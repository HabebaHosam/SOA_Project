# MediBook-10 — Clinic Appointment System

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Java-JDK%2011%2B-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white" alt="Java">
  <img src="https://img.shields.io/badge/Flask-Microservices-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Apache%20Tomcat-10.1-F8DC75?style=for-the-badge&logo=apachetomcat&logoColor=black" alt="Tomcat">
</p>

<div align="center">
  <h3>A Service-Oriented Architecture (SOA) Clinic Appointment &amp; Billing System</h3>
  <p>Built for <strong>IS434 — Service-Oriented Architecture</strong> · Team <strong>T = 10</strong></p>
</div>

---

## 📌 Overview

**MediBook** is a booking and billing system for a private clinic, designed with **Service-Oriented Architecture**. Patients register, browse doctors, pick a free time slot, book an appointment, see the price after the loyalty discount and insurance coverage, get a confirmation message, and can later cancel, reschedule, or have the visit completed by the doctor.

### Key Features

- 👤 **Patient Management:** register, log in, view profile and appointment history.
- 🩺 **Doctor Discovery:** browse doctors (filter by specialty) and their available slots.
- 📅 **Appointments:** book, cancel, complete, and reschedule (F2).
- 💳 **Billing & Insurance:** itemized price, loyalty discount, insurance coverage, invoices.
- 🔔 **Notifications:** EMAIL + SMS (printed to the console and logged) for CONFIRMED, CANCELLED, COMPLETED and RESCHEDULED.
- 🧑‍⚕️ **Doctor Dashboard (F1):** a doctor's appointments for a date, with "Mark completed".
- 🔐 **Security:** hashed passwords (never returned), parameterized SQL only.

---

## 👥 Team Members

| # | Full name | Student ID | GitHub |
|---|-----------|-----------:|--------|
| 1 | Bassant Tarek | 20231037 | [bassant2005](https://github.com/bassant2005) |
| 2 | Mariam Ehab | 20231160 | [Marria-m](https://github.com/Marria-m) |
| 3 | Rahma Bahgat | 20231056 | [RahmaBahgat](https://github.com/RahmaBahgat) |
| 4 | Rawda Raafat | 20231067 | [rawdaraafat](https://github.com/rawdaraafat) |
| 5 | Doha Yasser | 20231089 | [Doha-yasser](https://github.com/Doha-yasser) |
| 6 | Habeba Hossam | 20230117 | [HabebaHosam](https://github.com/HabebaHosam) |

---

## 🎯 Team Parameters (T = 10)

| Parameter | Value |
|-----------|-------|
| Clinic name | **MediBook-10** |
| Booking fee (never covered by insurance) | **30.00 EGP** (20 + T) |
| Loyalty threshold | **4 completed visits** (3 + (10 mod 3)) |
| Loyalty discount | **10%** |

The values are kept in one place per component: `config.py` (Billing and Notification) and `webapp/src/main/resources/config.properties` (web app).

---

## 🏗️ System Architecture

MediBook has **five independent Flask microservices**, a **Java JSP/Servlet web application** (UI and API gateway) and **one MySQL 8.0 database**. Every table belongs to exactly one service, and services talk to each other only through REST/JSON.

```text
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

### Who calls whom

| Service | Calls |
|---------|-------|
| Appointment (orchestrator) | Patient, Doctor & Schedule, Billing, Notification |
| Billing | Doctor & Schedule (fee), Patient (plan and visits) |
| Patient | Billing (check the insurance plan on register), Appointment (patient's appointments) |
| Notification | Appointment, Patient, Doctor & Schedule (twice), Billing (CONFIRMED only) |
| Doctor & Schedule | none |

### Components and ports

| Component | Technology | Port | Owned tables |
|-----------|-----------|-----:|--------------|
| Web Application | Java JSP, Jakarta Servlets, Tomcat 10.1, `HttpClient`, Gson | `8080` | — |
| Appointment Service | Python 3.8+, Flask | `5001` | `appointments` |
| Doctor & Schedule Service | Python 3.8+, Flask, MySQL | `5002` | `doctors`, `slots` |
| Billing Service | Python 3.8+, Flask, MySQL | `5003` | `insurance_plans`, `invoices` |
| Patient Service | Python 3.8+, Flask, MySQL, Werkzeug | `5004` | `patients` |
| Notification Service | Python 3.8+, Flask, MySQL | `5005` | `notification_log` |
| Database | MySQL 8.0, database `clinic_system` | `3306` | all 7 tables |

**Approach:** the official one — `mysql-connector-python` with hand-written, parameterized SQL (we did not use SQLAlchemy or Flask-Migrate).

---

## 🧩 Service & Feature Ownership

| Area | Phase 1 | Phase 2 | Phase 3 | Owner(s) |
|------|---------|---------|---------|----------|
| Database schema + sample data | `schema.sql`, `sample_data.sql` | — | — | Mariam Ehab |
| Doctor & Schedule Service | doctors, slots, safe `reserve` / `release` | — | F1 dashboard query (`GET /api/appointments?doctor_id=&date=`) | Mariam Ehab |
| Patient Service | register, login, profile, visits | — | `GET /api/patients/{id}/appointments` | Rawda Raafat (P1), Rahma Bahgat (P3) |
| Billing Service | `GET /plans/{code}` | quote, create / get invoice | `PUT /invoices/{id}/cancel` | Rahma Bahgat (P1–P2), Doha Yasser (cancel invoice) |
| Appointment Service | `/health` | book (steps 1–8), get, list | cancel, complete, reschedule (F2), failure compensation | Bassant Tarek |
| Notification Service | `/health`, error format, `notification_log` | `send`, `GET notifications` | all 4 message types, 503 handling | Doha Yasser |
| Web app (JSP) | register, login, index, slots | book, confirmation | my-appointments, Cancel, Reschedule UI, error page, Doctor Dashboard | Habeba Hossam, Rawda Raafat, Rahma Bahgat, Mariam Ehab |
| Postman collection | Phase 1 requests | Phase 2 requests | Phase 3 requests, 503 checks, saved examples | Doha Yasser |
| README + final demo | — | — | README, demo dry run, submission package | Doha Yasser |

Web app details: Phase 2 *book* and *confirmation* — Habeba Hossam and Rawda Raafat; *my-appointments* and the error-handling audit — Habeba Hossam; *CancelServlet* — Rahma Bahgat; *RescheduleServlet* and the Reschedule UI — Rawda Raafat; *Doctor Dashboard* (`DoctorDashboardServlet`, `doctor.jsp`) — Mariam Ehab.

---

## 📂 Repository Structure

```text
SOA_Project/
├── README.md
├── start_all.ps1            # starts the five Flask services
├── check_health.ps1         # prints UP / DOWN for each service
├── database/
│   ├── schema.sql
│   └── sample_data.sql
├── services/
│   ├── appointment/         # app.py, config.py, db.py, errors.py, routes/appointments.py
│   ├── doctor_schedule/     # app.py, config.py, db.py, errors.py, routes/doctors.py, routes/slots.py
│   ├── billing/             # app.py, config.py, db.py, errors.py, pricing.py, routes/billing.py, routes/plans.py
│   ├── patient/             # app.py, config.py, db.py, errors.py, routes/patients.py
│   └── notification/        # app.py, config.py, db.py, errors.py, routes/notifications.py
├── webapp/                  # Maven project: pom.xml, src/main/java, src/main/webapp
└── postman/
    └── medibook-10.postman_collection.json
```

---

## 🚀 Getting Started (step by step)

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.8+ |
| MySQL | 8.0 (for example through XAMPP) |
| Java JDK | 11+ |
| Apache Maven | 3.9 |
| Apache Tomcat | **10.1** (not 9, not 11 — the code uses `jakarta.*`) |
| Postman | latest |

### 1. Clone the repository

```bash
git clone https://github.com/Marria-m/SOA_Project.git
cd SOA_Project
```

### 2. Start MySQL and create the database

1. Start MySQL (XAMPP Control Panel → **Start** next to MySQL).
2. Run the two scripts **in this order** (phpMyAdmin → *SQL* tab, MySQL Workbench, or the command line):

```sql
SOURCE database/schema.sql;
SOURCE database/sample_data.sql;
```

This creates the `clinic_system` database and its 7 tables, inserts 5 doctors, 20 slots and 3 insurance plans (BASIC, GOLD, STAFF), and creates the limited `clinic_user` account (`SELECT, INSERT, UPDATE` only).

> Do **not** insert patients with SQL. Patients are created through `POST /api/patients/register` so their passwords are hashed.

If `CREATE USER` reports that the user already exists, it is already set up — continue.

### 3. Check each service's `config.py`

Make sure the database settings match your MySQL (`DB_HOST`, `DB_PORT=3306`, `DB_NAME=clinic_system`, `DB_USER=clinic_user`, `DB_PASSWORD`) and that the team number is `T = 10` where it is used (Billing and Notification).

### 4. Install dependencies and start the five services

Each service runs in its own terminal:

```bash
cd services/doctor_schedule
pip install -r requirements.txt
python app.py
```

Repeat for every service:

| Service | Directory | Port |
|---------|-----------|-----:|
| Appointment | `services/appointment` | `5001` |
| Doctor & Schedule | `services/doctor_schedule` | `5002` |
| Billing | `services/billing` | `5003` |
| Patient | `services/patient` | `5004` |
| Notification | `services/notification` | `5005` |

Or start all five with `.\start_all.ps1` (PowerShell, from the repository root). Then verify them:

```powershell
.\check_health.ps1      # all five lines must show UP
```

Each service also answers `GET /health` with `{"service": "<name>", "status": "UP"}`.

### 5. Build and run the web app (Maven + Tomcat 10.1)

```bash
cd webapp
mvn clean package
```

1. Copy `webapp/target/medibook.war` into Tomcat's `webapps/` folder.
2. Start Tomcat 10.1 (`bin/startup.bat` on Windows).
3. Open **http://localhost:8080/medibook/** (the context path is the WAR file name).

Service URLs and the team number are in `webapp/src/main/resources/config.properties`.

### 6. Postman

Import `postman/medibook-10.postman_collection.json` and run the folders in this order: **Patient → Doctor & Schedule → Billing → Appointment → Notification**. The last folder, *MANUAL 503 checks*, is run by hand: stop the service named in the request, send it, expect `503`, and start the service again. Each run books one slot of doctors 1, 2 and 3; reset them with `UPDATE slots SET status = 'AVAILABLE';`.

---

## 💰 Price Calculation (Billing)

```text
loyalty_discount  = 10% of the fee  if completed_visits >= 4, otherwise 0
after_discount    = fee - loyalty_discount
insurance_covered = after_discount * coverage_percent / 100   (capped at max_coverage; 0 without a plan)
booking_fee       = 30.00 EGP       (never covered by insurance)
total             = after_discount - insurance_covered + booking_fee
```

Example — Dr. Mona Khaled (600.00), GOLD patient (80%, cap 500):

| Completed visits | Discount | Insurance | Total |
|-----------------:|---------:|----------:|------:|
| 0–3 | 0.00 | 480.00 | **150.00 EGP** |
| 4 or more | 60.00 | 432.00 | **138.00 EGP** |

---

## 🔌 API Conventions & Failure Handling

- JSON everywhere. Money has 2 decimals (`150.00`), dates are `YYYY-MM-DD`, times are `HH:MM`.
- Every service calls another with `requests` and `timeout=3`; if it is down, the answer is `503 SERVICE_UNAVAILABLE` — never an HTML page.
- No service reads another service's tables.
- Passwords are stored hashed and never returned.

Every error uses one format:

```json
{ "error": { "code": "SLOT_NOT_AVAILABLE", "message": "This slot is already booked" } }
```

| Status | Meaning |
|-------:|---------|
| 400 | `VALIDATION_ERROR` |
| 401 | `INVALID_CREDENTIALS` |
| 404 | `NOT_FOUND` |
| 409 | `SLOT_NOT_AVAILABLE`, `EMAIL_EXISTS`, `INVALID_STATUS`, `CONFLICT` |
| 503 | `SERVICE_UNAVAILABLE` |

**Concurrency safety:** a slot is reserved with one atomic statement and its `rowcount` is checked:

```sql
UPDATE slots SET status = 'BOOKED' WHERE slot_id = %s AND status = 'AVAILABLE';
```

**Booking flow and compensation:** validate → check the patient → check the slot and doctor → reserve the slot → insert the appointment → create the invoice → send the notification.

- If Billing fails or times out, Appointment cancels the invoice (Billing may have created it before timing out), releases the slot, marks the appointment `CANCELLED`, and returns `503`.
- If Notification fails, the booking still succeeds and the response contains `"notification": "FAILED"`.
- An invoice is unique per appointment (`appointment_id UNIQUE`), so a second create returns `409`.

---

## 🎬 Demo Script

Register → Login → Browse doctors and slots → Book → Confirmation (price breakdown; EMAIL and SMS in the Notification console) → Cancel (the slot is bookable again) → Complete (the patient's visit count goes up by 1) → Reschedule (F2) → Doctor Dashboard (F1) → stop one service and show a clean `503` message.

---

## 🗺️ Project Roadmap

### Phase 1 — Foundations
- [x] Database schema and sample data
- [x] Doctor & Schedule Service
- [x] Patient Service (registration, login, profile, visits)
- [x] Billing Service (insurance plan lookup)
- [x] Health endpoints for all five services
- [x] JSP pages: Register, Login, Index, Slots

### Phase 2 — Booking
- [x] Billing quote and invoice generation
- [x] Appointment booking orchestration
- [x] Notification Service implementation
- [x] JSP pages: Book and Confirmation
- [x] Postman collection and error-case tests

### Phase 3 — Full System
- [x] Appointment cancellation and completion
- [x] Failure compensation and HTTP 503 handling
- [x] My Appointments and Error pages
- [x] Doctor Dashboard (F1)
- [x] Appointment Rescheduling (F2)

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
        <img src="https://github.com/HabebaHosam.png" width="110" height="110" style="border-radius: 50%;" alt="Habeba Hossam">
        <br><br>
        <strong>Habeba Hossam</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/bassant2005">
        <img src="https://github.com/bassant2005.png" width="110" height="110" style="border-radius: 50%;" alt="Bassant Tarek">
        <br><br>
        <strong>Bassant Tarek</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/Marria-m">
        <img src="https://github.com/Marria-m.png" width="110" height="110" style="border-radius: 50%;" alt="Mariam Ehab">
        <br><br>
        <strong>Mariam Ehab</strong>
      </a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://github.com/RahmaBahgat">
        <img src="https://github.com/RahmaBahgat.png" width="110" height="110" style="border-radius: 50%;" alt="Rahma Bahgat">
        <br><br>
        <strong>Rahma Bahgat</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/rawdaraafat">
        <img src="https://github.com/rawdaraafat.png" width="110" height="110" style="border-radius: 50%;" alt="Rawda Raafat">
        <br><br>
        <strong>Rawda Raafat</strong>
      </a>
    </td>
    <td align="center" width="33%">
      <a href="https://github.com/Doha-yasser">
        <img src="https://github.com/Doha-yasser.png" width="110" height="110" style="border-radius: 50%;" alt="Doha Yasser">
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
  <h3>MediBook-10 — Making Clinic Visits Simpler.</h3>
  <p><sub>IS434 — Service-Oriented Architecture Project</sub></p>
</div>

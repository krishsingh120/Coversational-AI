# 🏥 Hospital Appointment System – VAPI Voice Agent Backend

## 1. Project Summary

The Hospital Appointment System is an AI-powered backend application that allows patients to **schedule, cancel, and list hospital appointments using natural-language voice interactions**.

The system integrates with a VAPI Voice Assistant, which converts patient speech into structured JSON tool calls and communicates with the backend through REST APIs.

The backend is developed using **FastAPI, Python, SQLAlchemy, and SQLite**. A Streamlit dashboard is also provided to test all functionalities locally without depending on paid VAPI voice credits.

**Main objective:** Build a lightweight, cost-effective backend that demonstrates REST API development, database integration, ORM, request validation, and AI voice-agent tool integration.

### Key Features

- Schedule new hospital appointments.
- Cancel appointments using soft deletion.
- List all active appointments for a particular date.
- Integrate backend APIs with VAPI custom tools.
- Test all functionalities using a Streamlit dashboard.
- Store appointment data persistently using SQLite.

---

## 2. High-Level Design (HLD)

```text
       ┌──────────────────────────┐
       │     VAPI Voice Agent     │
       │                          │
       │ Speech → Intent → JSON   │
       └────────────┬─────────────┘
                    │
                    │ HTTPS / JSON
                    │
       ┌────────────▼─────────────┐
       │   Streamlit Dashboard    │
       │    (Testing Client)      │
       └────────────┬─────────────┘
                    │
                    ▼
       ┌──────────────────────────┐
       │     FastAPI Backend      │
       │                          │
       │  • REST API Endpoints    │
       │  • Pydantic Validation   │
       │  • Dependency Injection │
       │  • Business Logic        │
       └────────────┬─────────────┘
                    │
                    │ SQLAlchemy ORM
                    ▼
       ┌──────────────────────────┐
       │     SQLite Database      │
       │                          │
       │     Appointments Table   │
       └──────────────────────────┘
```

### Architecture Components

1. **VAPI Voice Agent:** Handles speech-to-text, intent understanding, tool calling, and text-to-speech.
2. **Streamlit Dashboard:** Provides a simple interface to test backend functionality without using VAPI credits.
3. **FastAPI Backend:** Handles HTTP requests, validates input, executes business logic, and returns JSON responses.
4. **SQLAlchemy ORM:** Acts as the bridge between Python application code and the database.
5. **SQLite:** Stores appointment records in a local database file.

---

## 3. Project Structure

```text
├── Backend/
│   ├── __init__.py
│   └── backend.py          # FastAPI application and endpoints
│
├── DB/
│   ├── __init__.py
│   └── database.py         # Engine, SessionLocal, ORM model
│
├── Frontend/
│   └── dummy_frontend.py   # Streamlit testing dashboard
│
├── backend.py              # Root entry point
├── database.py             # Database re-export
├── db_demo.py              # Raw SQL database inspection
├── appointments_db.db      # SQLite database (auto-created)
├── pyproject.toml          # Dependencies
└── README.md
```

---

## 4. Execution Flow & Working

The project has two ways of interacting with the backend:

- Through the VAPI Voice Assistant.
- Through the Streamlit Testing Dashboard.

Both communicate with the same FastAPI endpoints.

### A. Application Startup Flow

1. Install the required dependencies.
2. Run `python backend.py`.
3. Uvicorn starts the FastAPI server on port `4444`.
4. FastAPI's lifespan context manager executes `init_db()`.
5. `Base.metadata.create_all(bind=engine)` creates the database tables if they do not exist.
6. The backend becomes ready to accept HTTP requests.
7. Run the Streamlit dashboard in another terminal to test the APIs.

### B. Request Execution Flow

Consider a patient saying:

"Book an appointment for Hassan tomorrow at 9 AM for a checkup."

The following steps take place:

1. **User Input:** Patient speaks to the VAPI voice assistant.
2. **Intent Recognition:** VAPI understands that the patient wants to schedule an appointment.
3. **Tool Calling:** VAPI extracts the required information and generates structured JSON.
4. **HTTP Request:** VAPI sends a POST request to the FastAPI endpoint.
5. **Validation:** Pydantic validates the incoming request data.
6. **Database Session:** FastAPI's `Depends(get_db)` provides a SQLAlchemy session.
7. **Database Operation:** SQLAlchemy ORM inserts the appointment into SQLite.
8. **Response:** FastAPI returns a JSON response containing appointment details.
9. **Voice Response:** VAPI uses the backend response to confirm the booking to the patient.

The Streamlit dashboard follows the same backend request flow, except that the user enters the information through a UI instead of speaking.

### C. Available API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/schedule_appointment/` | POST | Schedule an appointment |
| `/cancel_appointment/` | POST | Cancel appointments |
| `/list_appointments/` | POST | List active appointments |
| `/` | GET | Check backend connectivity |

**Schedule Appointment:**

```json
{
  "patient_name": "Hassan",
  "reason": "Annual checkup",
  "start_time": "2026-12-15T09:00:00"
}
```

**Cancel Appointment:**

```json
{
  "patient_name": "Hassan",
  "date": "2026-12-15"
}
```

**List Appointments:**

```json
{
  "date": "2026-12-15"
}
```

---

## 5. Database Design

The project uses SQLite with SQLAlchemy ORM.

### Appointment Table

| Column | Type | Description |
|---|---|---|
| `id` | Integer | Primary key |
| `patient_name` | String | Patient name |
| `reason` | String | Appointment reason |
| `start_time` | DateTime | Appointment date and time |
| `canceled` | Boolean | Cancellation status |
| `created_at` | DateTime | Record creation time |

### Important Implementation Concepts

**1. SQLAlchemy ORM**

Instead of writing raw SQL for every operation, SQLAlchemy maps Python classes to database tables and allows us to perform database operations using Python objects.

**2. Dependency Injection – `Depends(get_db)`**

The `get_db()` generator creates a database session, yields it to the API endpoint, and closes it in a `finally` block.

This ensures proper database session cleanup after every request.

**3. Soft Deletion**

Instead of permanently deleting an appointment, the system updates:

```python
appointment.canceled = True
```

This preserves appointment history and helps maintain an audit trail.

Canceled appointments are excluded from active appointment listings.

**4. Date Filtering**

The system uses a half-open date range to retrieve appointments for a particular day.

```python
start_dt = datetime.combine(date, time.min)
end_dt = start_dt + timedelta(days=1)

query.filter(
    Appointment.start_time >= start_dt,
    Appointment.start_time < end_dt
)
```

This avoids applying date-casting functions directly to the database column and can work efficiently with an index on `start_time`.

---

## 6. Tech Stack – Alternatives & Why I Chose Them

The main design consideration was building a working project with **zero or minimal cost**, without depending on paid cloud services, managed databases, or voice-agent credits during development and testing.

| Component | Selected Technology | Alternatives | Why Selected? |
|---|---|---|---|
| Backend | FastAPI | Flask, Django, Express.js | Lightweight, automatic API documentation, Pydantic validation, and dependency injection. |
| Language | Python | JavaScript, Go, Java | Simple syntax and strong ecosystem for AI integrations. |
| Database | SQLite | PostgreSQL, MySQL, MongoDB | Free, serverless, no separate database setup, and stores data locally. |
| ORM | SQLAlchemy | Django ORM, Raw SQL | Flexible ORM, database abstraction, and easy database switching. |
| API Server | Uvicorn | Hypercorn, Gunicorn | Lightweight ASGI server designed for FastAPI applications. |
| Testing UI | Streamlit | React, Next.js, HTML/CSS | Build a functional testing interface using Python with minimal code. |
| Voice Agent | VAPI | Twilio + Whisper + Custom LLM | Provides speech processing, LLM orchestration, and voice responses through an integrated platform. |
| Public Tunneling | ngrok | Cloudflare Tunnel, LocalTunnel | Exposes the locally running backend through a public HTTPS URL for integration testing. |

### Why These Technologies Are a Good Fit for a Student Project

**FastAPI instead of Flask/Django**

- Automatic Swagger documentation at `/docs`.
- Built-in integration with Pydantic.
- Dependency injection through `Depends()`.
- Less boilerplate for a small REST API project.

**SQLite instead of PostgreSQL/MySQL**

- No database server installation.
- No hosting or cloud database charges.
- Stores everything in a local `.db` file.
- SQLAlchemy makes migration to PostgreSQL easier.

**Streamlit instead of React/Next.js**

- No separate frontend backend setup.
- No need to write JavaScript or CSS for a basic testing dashboard.
- Can test the same REST APIs without consuming VAPI credits.

**VAPI instead of building a complete voice pipeline**

- Handles speech-to-text, LLM-based intent understanding, tool calling, and text-to-speech.
- Avoids implementing and maintaining multiple voice-processing services.
- The actual voice integration can be demonstrated when credits are available.

**Cost-saving development strategy:**

The backend is independent of VAPI. I can develop, debug, and test the entire appointment-management workflow through Streamlit or Swagger UI for free. VAPI is only required when testing the actual voice interaction.

---

## 7. Setup & Execution Steps

### Prerequisites

- Python 3.11+
- `uv` or `pip`
- Git

### Step 1: Clone Repository

```bash
git clone <repo-url>
cd vapi-voice-agent
```

### Step 2: Install Dependencies

Using uv:

```bash
uv venv
uv sync
```

Or using pip:

```bash
pip install fastapi sqlalchemy streamlit uvicorn requests
```

### Step 3: Start Backend

```bash
python backend.py
```

Backend runs at:

`http://127.0.0.1:4444`

### Step 4: Start Streamlit Dashboard

Open another terminal:

```bash
streamlit run Frontend/dummy_frontend.py
```

### Step 5: Test APIs

Open Swagger UI:

`http://127.0.0.1:4444/docs`

You can schedule, cancel, and list appointments directly.

### Step 6: Optional VAPI Integration

- Start ngrok to expose the local backend.
- Configure the public HTTPS URL in VAPI.
- Define the three custom tool functions with matching JSON schemas.
- Test actual voice-based appointment booking.

---

## 8. Important Interview Questions & Answers

### Q1. Explain your project architecture.

The project follows a simple client-server architecture. VAPI or Streamlit acts as the client, FastAPI handles the business logic and REST APIs, SQLAlchemy manages database operations, and SQLite stores appointment data. Both clients use the same backend endpoints.

### Q2. Why did you choose FastAPI over Flask?

FastAPI provides automatic request validation using Pydantic, dependency injection, native async support, and automatic Swagger documentation. It requires less boilerplate and is suitable for building lightweight APIs.

### Q3. What is SQLAlchemy ORM?

SQLAlchemy is an Object Relational Mapper that maps Python classes to relational database tables. It allows developers to perform CRUD operations using Python objects instead of writing raw SQL queries for every operation.

### Q4. How does `Depends(get_db)` work?

`Depends()` is FastAPI's dependency injection mechanism. It executes the `get_db()` generator, provides the yielded database session to the endpoint, and ensures the generator's cleanup code runs after the request.

### Q5. Why did you use soft deletion?

In healthcare applications, maintaining historical records is important. Instead of permanently deleting appointments, I update the `canceled` flag to `True`. This preserves appointment history while excluding canceled records from active queries.

### Q6. Why SQLite instead of PostgreSQL?

SQLite is free, lightweight, and requires no separate database server. It is ideal for a small student project and local development. For production or concurrent workloads, I would prefer PostgreSQL.

### Q7. Why is `check_same_thread=False` used?

SQLite normally restricts a connection to the thread that created it. Setting `check_same_thread=False` disables this restriction, allowing SQLAlchemy connections to be used across threads. However, each request must still use its own properly managed session.

### Q8. How do you handle date-based appointment queries?

I calculate the start of the requested date and the start of the following date. Then I filter using `start_time >= start_dt` and `start_time < end_dt`. This retrieves all appointments for that day without missing records at the end of the day.

### Q9. How does VAPI communicate with your backend?

VAPI converts the patient's speech into structured information using its LLM and invokes a configured custom tool. It sends an HTTP request with JSON parameters to the corresponding FastAPI endpoint. The backend processes the request and returns a JSON response that VAPI can use to generate a voice response.

### Q10. How did you test the application without VAPI credits?

I created a Streamlit testing dashboard that communicates directly with the FastAPI backend. I can perform the same scheduling, cancellation, and listing operations without making any VAPI calls. Swagger UI is another option for testing the API contracts.

### Q11. How would you improve this project for production?

- Replace SQLite with PostgreSQL.
- Use Alembic for database migrations.
- Add appointment slot-conflict validation.
- Implement authentication and role-based authorization.
- Add proper logging and centralized exception handling.
- Introduce automated tests using Pytest and FastAPI TestClient.
- Handle concurrent booking requests using database transactions and appropriate constraints.

### Q12. What happens if two patients book the same time slot?

The current implementation needs slot-conflict validation. I would add a database-level constraint or transactional booking mechanism to prevent overlapping bookings. For a hospital system, slot availability should also consider the doctor and appointment duration.

---

## 9. Future Improvements

- Doctor availability and department management.
- Prevent double booking and overlapping appointment slots.
- Patient authentication and role-based access control.
- Appointment reminders through email or SMS.
- PostgreSQL integration and production deployment.
- Automated unit and integration testing.

## 10. Key Takeaways for Interview

Be prepared to explain these concepts practically:

1. FastAPI request lifecycle and Pydantic validation.
2. Dependency Injection using `Depends()`.
3. SQLAlchemy ORM and database session management.
4. SQLite configuration and `check_same_thread=False`.
5. Soft deletion versus hard deletion.
6. Date filtering using half-open intervals.
7. REST API design and HTTP methods.
8. VAPI custom tools and structured JSON function calling.
9. Why Streamlit is useful for zero-cost backend testing.
10. Production improvements: PostgreSQL, migrations, concurrency, and validation.

**One-line project explanation:**

"I built a lightweight hospital appointment management backend using FastAPI and SQLite, integrated with a VAPI voice assistant through custom function calling. Patients can schedule, cancel, and list appointments using natural language, while a Streamlit dashboard allows me to test the entire backend independently without spending money on voice-agent credits."

# AgriHelper — Setup & Run Guide

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.11+ | python.org |
| MySQL | 8.0+ | dev.mysql.com |
| pip | latest | bundled with Python |

---

## 1. Clone / Download the Project

```bash
# Place the agrihelper/ folder anywhere on your machine
cd agrihelper
```

---

## 2. Create a Python Virtual Environment

```bash
python -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

---

## 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Set Up MySQL Database

### 4a. Log in to MySQL
```bash
mysql -u root -p
```

### 4b. Run the schema script
```sql
SOURCE /full/path/to/agrihelper/database/schema.sql;
```
Or from the terminal:
```bash
mysql -u root -p < database/schema.sql
```

This creates the `agrihelper` database, all tables, and seeds it with 5 crops (Rice, Wheat, Tomato, Cotton, Maize) with full learning content.

---

## 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your MySQL credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=agrihelper
DB_USER=root
DB_PASSWORD=your_actual_password

SECRET_KEY=replace-with-a-long-random-string-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

APP_HOST=127.0.0.1
APP_PORT=8000
DEBUG=True

MOISTURE_LOW_THRESHOLD=30
MOISTURE_HIGH_THRESHOLD=80
```

> **Security:** Generate a strong SECRET_KEY:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

---

## 6. Start the Application

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The app is now running at: **http://127.0.0.1:8000**

---

## 7. Open in Browser

| URL | Page |
|-----|------|
| http://127.0.0.1:8000 | Login |
| http://127.0.0.1:8000/register | Register |
| http://127.0.0.1:8000/dashboard/learner | Learner Dashboard |
| http://127.0.0.1:8000/dashboard/farmer | Farmer Dashboard |
| http://127.0.0.1:8000/dashboard/premium_farmer | Premium Farmer Dashboard |
| http://127.0.0.1:8000/dashboard/buyer | Buyer Dashboard |
| http://127.0.0.1:8000/docs | Swagger API Docs (FastAPI auto-generated) |

---

## 8. Create Test Accounts

Go to http://127.0.0.1:8000/register and create one account per role:

1. **Learner** — browse the crop library
2. **Farmer** — track expenses, view buyers, financial summary
3. **Premium Farmer** — all farmer features + soil sensor dashboard
4. **Buyer** — create purchase listings that farmers can see

---

## 9. Sensor Integration (Premium Farmer)

### Hardware Setup
Your soil moisture sensor should POST to:
```
POST http://127.0.0.1:8000/api/sensor/reading
Content-Type: application/json

{
  "farmer_id": <your_user_id>,
  "sensor_id": "SENSOR-01",
  "moisture_pct": 45.5,
  "temperature_c": 28.2
}
```

### Testing with the built-in simulator
On the Premium Farmer dashboard → **Soil Sensor** section → use the **Simulate Sensor Reading** panel.

### Alert thresholds (configurable in `.env`)
| Setting | Default | Behaviour |
|---------|---------|-----------|
| `MOISTURE_LOW_THRESHOLD` | 30% | Triggers `low_moisture` alert |
| `MOISTURE_HIGH_THRESHOLD` | 80% | Triggers `high_moisture` alert |

Alerts appear instantly on the sensor panel and can be dismissed with a click.

---

## Project Structure

```
agrihelper/
├── main.py                         ← FastAPI app entry point
├── .env.example                    ← Environment variable template
├── requirements.txt                ← Python dependencies
│
├── backend/
│   ├── core/
│   │   ├── config.py               ← Pydantic settings
│   │   ├── database.py             ← SQLAlchemy engine & session
│   │   └── security.py             ← JWT, password hashing, role guards
│   ├── models/
│   │   ├── user.py                 ← User & Role ORM models
│   │   └── domain.py               ← All domain models (crops, expenses, etc.)
│   ├── schemas/
│   │   └── schemas.py              ← All Pydantic request/response schemas
│   └── routes/
│       ├── auth.py                 ← /api/auth/* (register, login, me)
│       ├── learner.py              ← /api/learner/* (crop library)
│       ├── farmer.py               ← /api/farmer/* (profile, expenses, financials, buyers)
│       ├── buyer.py                ← /api/buyer/* (listings CRUD)
│       ├── sensor.py               ← /api/sensor/* (readings, alerts)
│       └── messages.py             ← /api/messages/* (inbox, send)
│
├── frontend/
│   ├── static/
│   │   ├── css/main.css            ← Global design system
│   │   └── js/utils.js             ← API client, auth, toast, modal helpers
│   └── templates/
│       ├── auth/
│       │   ├── login.html
│       │   └── register.html
│       ├── learner/dashboard.html
│       ├── farmer/dashboard.html
│       ├── premium_farmer/dashboard.html
│       └── buyer/dashboard.html
│
└── database/
    └── schema.sql                  ← Full MySQL schema + seed data
```

---

## API Reference

Full interactive docs available at: **http://127.0.0.1:8000/docs**

### Key Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | /api/auth/register | — | Register new user |
| POST | /api/auth/login | — | Login, get JWT |
| GET | /api/auth/me | Any | Current user info |
| GET | /api/learner/crops | Any | Crop list |
| GET | /api/learner/crops/{id} | Any | Crop detail with modules |
| GET | /api/farmer/expenses | Farmer+ | List expenses |
| POST | /api/farmer/expenses | Farmer+ | Add expense |
| GET | /api/farmer/financial-summary | Farmer+ | P&L + AI suggestion |
| GET | /api/farmer/buyers | Farmer+ | Active buyer listings |
| POST | /api/buyer/listings | Buyer | Create listing |
| POST | /api/sensor/reading | — | Ingest sensor data |
| GET | /api/sensor/readings | Premium Farmer | Recent readings |
| GET | /api/sensor/alerts | Premium Farmer | Alerts |
| POST | /api/messages/ | Any | Send message |
| GET | /api/messages/inbox | Any | Inbox |

---

## Troubleshooting

### `Access denied for user` (MySQL error)
→ Verify `DB_USER` and `DB_PASSWORD` in `.env`

### `ModuleNotFoundError`
→ Ensure your virtual environment is activated: `source venv/bin/activate`

### `Table already exists`
→ Safe to ignore — schema uses `CREATE TABLE IF NOT EXISTS`

### Browser shows blank page
→ Check the FastAPI terminal for errors; visit http://127.0.0.1:8000/docs to confirm API is running

### JWT 401 errors
→ Token may have expired (default 60 min). Log out and log back in.

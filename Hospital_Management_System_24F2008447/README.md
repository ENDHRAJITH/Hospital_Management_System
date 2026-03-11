# Hospital Management System (HMS)
**Roll Number:** 24F2008447  
**Project:** Hospital Management System — V2

---

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend API | Flask (Python) |
| Frontend UI | Vue.js 3 + Bootstrap 5 |
| Database | SQLite (via SQLAlchemy) |
| Caching | Redis + Flask-Caching |
| Background Jobs | Celery + Redis |
| Auth | JWT (Flask-JWT-Extended) |
| Mail | Flask-Mail (Gmail SMTP) |
| Charts | Chart.js (CDN) |

---

## Project Structure
```
HMS_24F2008447/
├── backend/
│   ├── app.py              # Flask app entry point
│   ├── config.py           # Configuration
│   ├── celery_config.py    # Celery setup
│   ├── requirements.txt
│   ├── .env.example
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py       # All SQLAlchemy models
│   ├── routes/
│   │   ├── auth.py         # Login, Register, Me
│   │   ├── admin.py        # Admin endpoints
│   │   ├── doctor.py       # Doctor endpoints
│   │   └── patient.py      # Patient endpoints
│   └── jobs/
│       └── tasks.py        # Celery background tasks
├── frontend/
│   ├── index.html          # Entry point (Jinja2 compatible)
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── api.js          # Axios instance
│       ├── router/index.js
│       ├── store/auth.js   # Pinia auth store
│       └── views/
│           ├── Login.vue
│           ├── Register.vue
│           ├── admin/      # Admin views
│           ├── doctor/     # Doctor views
│           └── patient/    # Patient views
├── run.sh                  # One-command startup
├── run_celery.sh           # Celery worker startup
└── README.md
```

---

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- Redis (for caching and Celery)

### Install Redis
```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# macOS
brew install redis
brew services start redis
```

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Edit .env with your settings
python3 app.py                     # Initializes DB + starts server
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Start Celery (for background jobs)
```bash
cd backend
source venv/bin/activate
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info  # In another terminal
```

### Or use the all-in-one script:
```bash
chmod +x run.sh
./run.sh
```

---

## Access the App
- **Frontend:** http://localhost:8080
- **Backend API:** http://localhost:5000

### Default Credentials
| Role | Username | Password |
|------|----------|----------|
| Admin | admin | Admin@123 |

> Doctors are created by Admin. Patients self-register.

---

## API Endpoints Summary

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Patient registration |
| POST | /api/auth/login | Login (all roles) |
| GET | /api/auth/me | Get current user |

### Admin (JWT required, role=admin)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/admin/dashboard | Stats overview |
| GET/POST | /api/admin/doctors | List / Add doctors |
| PUT/DELETE | /api/admin/doctors/:id | Edit / Deactivate doctor |
| GET | /api/admin/patients | List all patients |
| PUT | /api/admin/patients/:id | Edit patient info |
| GET | /api/admin/appointments | All appointments |
| GET/POST | /api/admin/departments | Departments CRUD |
| GET | /api/admin/search | Search doctors/patients |

### Doctor (JWT required, role=doctor)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/doctor/dashboard | Today/week appointments |
| GET | /api/doctor/appointments | All appointments |
| PUT | /api/doctor/appointments/:id/complete | Mark complete + add treatment |
| PUT | /api/doctor/appointments/:id/cancel | Cancel appointment |
| GET | /api/doctor/patients | Assigned patients |
| GET | /api/doctor/patients/:id/history | Patient history |
| GET/POST | /api/doctor/availability | Manage availability |
| PUT | /api/doctor/profile | Update profile |

### Patient (JWT required, role=patient)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/patient/dashboard | Overview |
| GET | /api/patient/doctors | Search doctors + availability |
| GET | /api/patient/doctors/:id/slots | Available time slots |
| GET/POST | /api/patient/appointments | List / Book appointment |
| PUT | /api/patient/appointments/:id | Reschedule |
| PUT | /api/patient/appointments/:id/cancel | Cancel |
| GET | /api/patient/history | Treatment history |
| PUT | /api/patient/profile | Update profile |
| POST | /api/patient/export | Trigger CSV export (async) |
| GET | /api/patient/export/status/:id | Check export status |
| GET | /api/patient/export/download/:id | Download CSV |

---

## Background Jobs

### 1. Daily Reminder (Celery Beat — 8:00 AM daily)
- Checks all appointments scheduled for today
- Sends email reminder + optional Google Chat webhook message

### 2. Monthly Activity Report (Celery Beat — 1st of each month)
- Generates HTML report for each doctor
- Shows all appointments, diagnoses, prescriptions from previous month
- Sent via email

### 3. CSV Export (User-Triggered Async)
- Patient triggers export from dashboard
- Celery task generates CSV with full treatment history
- Email notification sent when complete
- Patient can download from UI

---

## Configure Mail (Gmail)
1. Enable 2FA on Gmail
2. Create App Password: myaccount.google.com → Security → App Passwords
3. Update `.env`:
```
MAIL_USERNAME=your@gmail.com
MAIL_PASSWORD=your-app-password
```

## Configure Google Chat Webhook (Optional)
1. Open Google Chat → Space → Manage Webhooks
2. Copy webhook URL
3. Update `.env`: `GCHAT_WEBHOOK_URL=<your-url>`

---

## Caching
- Redis caching with 5-minute default TTL
- Automatically falls back to SimpleCache if Redis unavailable
- Applied to frequently-read data (departments, doctor lists)

---

## Features Implemented
- ✅ Role-based access (Admin / Doctor / Patient)
- ✅ JWT Authentication
- ✅ Admin: Full CRUD for doctors, patients, departments
- ✅ Admin: View all appointments, search functionality
- ✅ Doctor: Dashboard with today's & week's appointments
- ✅ Doctor: Mark appointment complete with diagnosis/prescription
- ✅ Doctor: Set availability for next 7 days
- ✅ Doctor: View full patient history
- ✅ Patient: Register, login, edit profile
- ✅ Patient: Search doctors by name/specialization
- ✅ Patient: View doctor availability (7 days)
- ✅ Patient: Book, reschedule, cancel appointments
- ✅ Patient: View treatment history with prescriptions
- ✅ Conflict prevention (no double-booking same slot)
- ✅ Daily reminder emails (Celery + Beat)
- ✅ Monthly doctor report via email (Celery + Beat)
- ✅ CSV export as async job (Celery)
- ✅ Redis caching with expiry
- ✅ Bootstrap responsive UI
- ✅ Chart.js dashboard charts
- ✅ Database created programmatically
- ✅ Admin pre-created programmatically

# Mental Health Tracker - Python Backend API

A comprehensive Python/Flask backend system with Firebase integration for managing patient records, treatment plans, and mental health tracking with AI-powered sentiment analysis.

## 🎯 Features

### Core Features
- **User Authentication**: JWT-based authentication with role-based access control
- **Patient Management**: Complete patient record management  
- **Mood Tracking**: Daily mood entries with AI sentiment analysis
- **AI Sentiment Analysis**: Auto-detection of suicidal ideation and distress
- **Medication Management**: Track medications and side effects
- **Automated Alerts**: Real-time alerts for critical conditions
- **Appointment Scheduling**: With automated reminders
- **Severity Classification**: AI-powered patient levels (Green/Yellow/Red)

## 📁 Project Structure

```
mental-health-backend-python/
├── app/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── config.py              # App configuration
│   │   └── firebase_config.py     # Firebase setup
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── auth_controller.py     # Authentication logic
│   │   ├── doctor_controller.py   # Doctor endpoints
│   │   ├── patient_controller.py  # Patient endpoints
│   │   ├── mood_controller.py     # Mood tracking
│   │   ├── medication_controller.py
│   │   ├── appointment_controller.py
│   │   └── alert_controller.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── auth.py                # JWT middleware
│   │   ├── validation.py          # Request validation
│   │   └── error_handler.py       # Error handling
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth_routes.py
│   │   ├── doctor_routes.py
│   │   ├── patient_routes.py
│   │   ├── mood_routes.py
│   │   ├── medication_routes.py
│   │   ├── appointment_routes.py
│   │   └── alert_routes.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── alert_service.py       # Alert generation
│   │   └── reminder_service.py    # Reminder scheduling
│   └── utils/
│       ├── __init__.py
│       ├── constants.py           # Application constants
│       └── helpers.py             # Helper functions
├── app.py                         # Main application
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment variables
├── .gitignore
└── README.md                      # This file
```

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **pip** (comes with Python)
- **Firebase Project** - [Create one](https://console.firebase.google.com/)
- **Firebase Service Account Key**

### Step 1: Clone or Download

```bash
cd mental-health-backend-python
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Firebase Setup

#### 4.1 Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Add Project"
3. Enter project name
4. Follow setup wizard

#### 4.2 Enable Firestore
1. In Firebase Console → "Firestore Database"
2. Click "Create Database"
3. Choose "Start in production mode"
4. Select region
5. Click "Enable"

#### 4.3 Get Service Account Key
1. Project Settings → Service Accounts
2. Click "Generate New Private Key"
3. Save the JSON file as `serviceAccountKey.json`
4. Place it in your project root

**IMPORTANT:** Never commit this file to git!

### Step 5: Environment Configuration

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Server Configuration
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000
SECRET_KEY=your-secret-key-min-32-chars-long

# JWT Configuration  
JWT_SECRET_KEY=your-jwt-secret-min-32-chars-long
JWT_ACCESS_TOKEN_EXPIRES=7
JWT_REFRESH_TOKEN_EXPIRES=30

# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=serviceAccountKey.json
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_DATABASE_URL=https://your-project.firebaseio.com

# CORS
FRONTEND_URL=http://localhost:3000

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=1000

# Alert Thresholds
CRITICAL_MOOD_THRESHOLD=3
CONCERNING_PATTERN_DAYS=5
LOW_MOOD_THRESHOLD=5

# Reminders
REMINDER_CHECK_INTERVAL=60
```

### Step 6: Generate Secret Keys

```bash
# Generate SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate JWT_SECRET_KEY
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the output to your `.env` file.

### Step 7: Start the Server

```bash
# Development mode
python3 app.py

# Or using Flask CLI
export FLASK_APP=app.py
flask run
```

You should see:

```
============================================================
🚀 Server running in development mode
📡 Listening on port 5000
🌐 API Base URL: http://localhost:5000/api
💊 Health Check: http://localhost:5000/health
============================================================
✅ Reminder scheduler initialized
 * Running on http://0.0.0.0:5000
```

### Step 8: Test the Setup

```bash
# Test health endpoint
curl http://localhost:5000/health

# Expected response:
{
  "success": true,
  "message": "Server is running",
  "timestamp": "2026-02-15T10:30:00",
  "environment": "development"
}
```

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Authentication

All protected endpoints require JWT token:
```
Authorization: Bearer <your-token>
```

### Endpoints

#### 🔐 Authentication (`/api/auth`)

**Register:**
```bash
POST /api/auth/register
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "password123",
  "role": "doctor",
  "name": "Dr. John Doe",
  "specialization": "Psychiatry",
  "license_number": "MD12345"
}
```

**Login:**
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "password123",
  "remember_me": true
}
```

**Verify Token:**
```bash
POST /api/auth/verify
Authorization: Bearer <token>
```

#### 👨‍⚕️ Doctor Routes (`/api/doctors`)

**Get Profile:**
```bash
GET /api/doctors/profile
Authorization: Bearer <doctor-token>
```

**Get Dashboard:**
```bash
GET /api/doctors/dashboard
Authorization: Bearer <doctor-token>
```

**Get All Patients:**
```bash
GET /api/doctors/patients?status=active&severity_level=red
Authorization: Bearer <doctor-token>
```

**Get Patient Details:**
```bash
GET /api/doctors/patients/{patient_id}
Authorization: Bearer <doctor-token>
```

**Update Patient Severity:**
```bash
PUT /api/doctors/patients/{patient_id}/severity
Authorization: Bearer <doctor-token>
Content-Type: application/json

{
  "severity_level": "red",
  "reason": "Recent suicidal ideation"
}
```

#### 🏥 Patient Routes (`/api/patients`)

**Get Profile:**
```bash
GET /api/patients/profile
Authorization: Bearer <patient-token>
```

**Create Patient (Doctor Only):**
```bash
POST /api/patients
Authorization: Bearer <doctor-token>
Content-Type: application/json

{
  "name": "Jane Smith",
  "age": 28,
  "gender": "female",
  "email": "jane@example.com",
  "contact_number": "1234567890",
  "address": "123 Main St"
}
```

#### 📊 Mood Tracking (`/api/mood-entries`)

**Create Mood Entry:**
```bash
POST /api/mood-entries
Authorization: Bearer <token>
Content-Type: application/json

{
  "patient_id": "patient-id",
  "mood_score": 7,
  "emotions": ["happy", "calm"],
  "sleep_hours": 8,
  "exercise_minutes": 30,
  "journal_entry": "Had a good day today.",
  "triggers_identified": []
}
```

**Get Mood Entries:**
```bash
GET /api/mood-entries/{patient_id}?limit=30
Authorization: Bearer <token>
```

#### 💊 Medications (`/api/medications`)

**Add Medication:**
```bash
POST /api/medications
Authorization: Bearer <doctor-token>
Content-Type: application/json

{
  "patient_id": "patient-id",
  "medication_name": "Sertraline",
  "dosage": "50mg",
  "frequency": "Once daily",
  "prescribed_date": "2026-02-15T00:00:00",
  "purpose": "Depression treatment"
}
```

**Track Medication Intake:**
```bash
POST /api/medications/tracking
Authorization: Bearer <patient-token>
Content-Type: application/json

{
  "medication_id": "med-id",
  "patient_id": "patient-id",
  "taken_at": "2026-02-15T09:00:00",
  "side_effects": [
    {"effect": "Nausea", "severity": "mild"}
  ],
  "effectiveness": 8
}
```

#### 📅 Appointments (`/api/appointments`)

**Create Appointment:**
```bash
POST /api/appointments
Authorization: Bearer <doctor-token>
Content-Type: application/json

{
  "patient_id": "patient-id",
  "doctor_id": "doctor-id",
  "date_time": "2026-02-20T14:00:00",
  "duration": 60,
  "type": "follow-up"
}
```

#### 🚨 Alerts (`/api/alerts`)

**Get Alerts:**
```bash
GET /api/alerts?is_read=false&severity=high
Authorization: Bearer <doctor-token>
```

**Mark as Read:**
```bash
PUT /api/alerts/{alert_id}/read
Authorization: Bearer <doctor-token>
```

## 🤖 AI Features

### Sentiment Analysis

Automatically analyzes journal entries for:
- **Suicidal ideation** (CRITICAL alerts)
- **Severe distress** (HIGH alerts)
- **Negative sentiment** (tracked for patterns)
- **Positive sentiment** (improvement tracking)

### Automated Alerts

Generated for:
- Suicidal thoughts detection
- Consistently low mood (5+ days)
- Significant mood decline
- Severe medication side effects
- Low medication effectiveness

### Severity Levels

- 🟢 **Green**: Stable/Improving (avg mood > 6)
- 🟡 **Yellow**: Moderate concern (avg mood 4-6)
- 🔴 **Red**: Critical (suicidal ideation, avg mood < 4)

## 🔧 Development

### Running Tests

```bash
pytest
```

### Code Style

```bash
# Install development dependencies
pip install black flake8

# Format code
black app/

# Lint code
flake8 app/
```

### Database Schema

See Firestore collections:
- `users` - Authentication
- `doctors` - Doctor profiles
- `patients` - Patient profiles
- `moodEntries` - Mood tracking
- `medications` - Prescriptions
- `medicationTracking` - Intake logs
- `appointments` - Appointments
- `alerts` - System alerts
- `reminders` - Scheduled reminders

## 🔒 Security

- JWT authentication
- Password hashing (bcrypt)
- Role-based access control
- Rate limiting
- CORS protection
- Input validation
- Firestore security rules

## 🚀 Deployment

### Using Gunicorn (Production)

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables for Production

```env
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=<strong-secret-key>
JWT_SECRET_KEY=<strong-jwt-key>
```

### Recommended Platforms
- **Google Cloud Run**: Serverless, auto-scaling
- **Heroku**: Easy deployment
- **AWS Elastic Beanstalk**: Full control
- **DigitalOcean**: Simple VPS

## 🐛 Troubleshooting

### Firebase Connection Error
```
Check FIREBASE_CREDENTIALS_PATH in .env
Verify serviceAccountKey.json exists
```

### Port Already in Use
```bash
# Find and kill process using port 5000
lsof -i :5000
kill -9 <PID>

# Or change PORT in .env
```

### Module Not Found
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

## 👥 For Your Team

### Backend Developers
- All code in `app/` directory
- Follow existing patterns
- Test endpoints before pushing

### Frontend Developers
- Base URL: `http://localhost:5000/api`
- All responses are JSON
- Include JWT in Authorization header
- See API documentation above

## 📄 License

Educational purposes. Modify as needed.

## 🎓 Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Firebase Admin SDK](https://firebase.google.com/docs/admin/setup)
- [JWT Introduction](https://jwt.io/introduction)

---

**Version:** 1.0.0  
**Last Updated:** February 2026  
**Tech Stack:** Python 3.8+, Flask, Firebase, JWT

For questions, check existing code or contact your team lead.

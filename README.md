# CareerSense AI

> **AI-powered, conversational, explainable career guidance platform.**
> Built for students, institutions, and administrators with role-based access, ML recommendations, and actionable skill gap analysis.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🤖 AI Career Buddy | NLP-powered chat that extracts skills, domain, and intent |
| 📋 Skill Assessment | Domain-specific question banks (not aptitude — real skills) |
| 🎯 ML Recommendations | RandomForest role matching with probability scores |
| 💡 Explainable AI | Feature importance, reasoning, confidence vs reality |
| 📊 Skill Gap Analysis | Missing & weak skills with learning recommendations |
| 🗺️ Personalized Roadmaps | Week-by-week learning paths per target role |
| 📈 Progress Tracking | Roadmap completion + post-learning validation |
| 🏛️ Campaign System | Institution-created career development programs |
| 👤 Role-Based Auth | Student / Institution / Admin with JWT |
| 📉 Dashboards | Chart.js analytics dashboards per role |

---

## 🏗️ Tech Stack

```
Backend    FastAPI (async) + SQLAlchemy + PostgreSQL
Frontend   Flask + Jinja2 + Bootstrap 5 + Chart.js
ML         scikit-learn (RandomForest) + pandas + numpy
NLP        Custom rule-based extractor (spaCy-ready)
Auth       JWT (python-jose) + bcrypt (passlib)
Deploy     Docker + Docker Compose
```

---

## 📁 Project Structure

```
career_sense_ai/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Pydantic settings
│   ├── database.py             # Async SQLAlchemy engine
│   ├── models/
│   │   ├── orm_models.py       # 16 ORM models
│   │   └── schemas.py          # Pydantic request/response schemas
│   ├── routers/
│   │   ├── auth.py             # /auth/register, /login, /me
│   │   ├── chat.py             # /chat (NLP), /chat/history
│   │   ├── assessment.py       # /assessment/{domain}, /submit
│   │   ├── career.py           # domain, confidence, recommend, skill-gap, roadmap, progress, post-test, explain
│   │   ├── campaign.py         # /campaign, /campaign/create, /enroll
│   │   └── dashboard.py        # /dashboard/student, /institution, /admin
│   ├── ml/
│   │   └── ml_service.py       # Singleton ML service (model cache)
│   ├── nlp/
│   │   └── nlp_service.py      # Skill/domain/intent extraction
│   ├── services/
│   │   └── question_bank.py    # Full question bank + roadmaps
│   └── utils/
│       └── auth.py             # JWT helpers + role dependency
├── frontend/
│   ├── app.py                  # Flask app + API proxy routes
│   ├── static/
│   │   ├── css/main.css        # Full custom dark design system
│   │   └── js/main.js          # Chart.js helpers + API utils
│   └── templates/
│       ├── base.html           # Sidebar layout (role-aware)
│       ├── landing.html        # Public landing page
│       ├── login.html / register.html
│       ├── student/            # All student pages
│       ├── institution/        # Institution dashboard + campaign create
│       └── admin/              # Admin analytics dashboard
├── database/
│   └── schema.sql              # PostgreSQL schema (15 tables)
├── ml_training/
│   └── train.py                # Generates model.pkl
├── init_db.py                  # DB init + seed script
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── .env.example
```

---

## ⚡ Quick Start

### Option A — Docker Compose (Recommended)

```bash
# 1. Clone and configure
git clone <repo>
cd career_sense_ai
cp .env.example .env
# Edit .env with your SECRET_KEY etc.

# 2. Start everything
docker-compose up --build

# 3. Open
# Frontend: http://localhost:5000
# API Docs: http://localhost:8000/api/docs
```

### Option B — Local Development

```bash
# 1. PostgreSQL must be running
createdb careersense
psql -d careersense -f database/schema.sql

# 2. Backend
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload --port 8000

# 3. Seed database (optional but recommended)
python init_db.py

# 4. Train ML model (optional)
pip install scikit-learn pandas numpy
python ml_training/train.py

# 5. Frontend (new terminal)
pip install -r frontend/requirements.txt
python frontend/app.py
```

---

## 🔌 API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /auth/register | ✗ | Register student/institution/admin |
| POST | /auth/login | ✗ | Login, returns JWT |
| GET | /auth/me | ✓ | Current user info |
| POST | /chat | ✓ | AI Career Buddy message |
| GET | /chat/history | ✓ | Chat history |
| GET | /domain | ✓ | List all domains |
| POST | /domain | ✓ | Select a domain |
| GET | /assessment/{domain} | ✓ | Get domain questions |
| POST | /assessment/submit | ✓ | Submit answers, get score |
| POST | /confidence | ✓ | Submit self-rating, get gap analysis |
| GET | /recommend/{user_id} | ✓ | ML role recommendations |
| GET | /explain/{user_id} | ✓ | XAI explanation |
| GET | /skill-gap/{user_id} | ✓ | Skill gap analysis |
| GET | /roadmap/{role} | ✓ | Learning roadmap |
| POST | /progress | ✓ | Update roadmap progress |
| GET | /progress/{user_id} | ✓ | Get progress |
| POST | /post-test | ✓ | Post-learning validation |
| GET | /campaign/{user_id} | ✓ | User campaigns |
| POST | /campaign/create | ✓ Institution | Create campaign |
| POST | /campaign/enroll/{id} | ✓ | Enroll in campaign |
| GET | /dashboard/student | ✓ | Student analytics |
| GET | /dashboard/institution | ✓ Institution | Institution analytics |
| GET | /dashboard/admin | ✓ Admin | Platform analytics |
| GET | /health | ✗ | Health check |

---

## 🔐 Authentication

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"student@test.com","full_name":"Jane Doe","password":"pass1234","role":"student"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"student@test.com","password":"pass1234"}'

# Use token
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer <token>"
```

---

## 🤖 ML System

The recommendation engine uses a **RandomForestClassifier** trained on synthetic career data with these features:

| Feature | Weight (approx) |
|---|---|
| Assessment Score | 40% |
| Proficiency Average | 30% |
| Skill Count | 20% |
| Confidence Rating | 10% |

If no trained model is found, the system falls back to a **heuristic probability engine** that produces meaningful results without the model file.

Train the model:
```bash
python ml_training/train.py
# Output: ml_training/model.pkl, ml_training/encoder.pkl
```

---

## 🎨 UI Pages

| Page | Role | Description |
|------|------|-------------|
| `/` | Public | Landing page |
| `/login` | Public | JWT login |
| `/register` | Public | Role-based registration |
| `/student/dashboard` | Student | Stats, charts, quick actions |
| `/student/chat` | Student | AI Career Buddy chatbot |
| `/student/assessment` | Student | Domain selection + questions |
| `/student/recommend` | Student | ML roles + XAI |
| `/student/skill-gap` | Student | Missing/weak skills |
| `/student/roadmap` | Student | Week-by-week learning path |
| `/student/progress` | Student | Completion tracking |
| `/student/campaign` | Student | Enroll in campaigns |
| `/institution/dashboard` | Institution | Analytics + campaign list |
| `/institution/campaign/create` | Institution | Launch campaign |
| `/admin/dashboard` | Admin | Platform-wide analytics |

---

## 🗄️ Database Schema

15 tables:
`roles`, `users`, `institutions`, `domains`, `skills`, `questions`,
`user_skills`, `user_domains`, `confidence`, `scores`, `recommendations`,
`skill_gap`, `roadmap`, `progress`, `post_tests`, `chat_messages`,
`campaigns`, `campaign_enrollments`

---

## 📋 Production Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=false`
- [ ] Use HTTPS in production
- [ ] Run `python ml_training/train.py` to generate model
- [ ] Run `python init_db.py` to initialize DB with seed data
- [ ] Set appropriate `ALLOWED_ORIGINS` for CORS
- [ ] Use a production WSGI server (gunicorn) for Flask
- [ ] Add rate limiting to auth endpoints
- [ ] Set up database backups

---

## 📄 License

MIT License – CareerSense AI

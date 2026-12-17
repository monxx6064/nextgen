# Beginner-Friendly Step-by-Step Setup Guide

## Option 1: Docker Compose (Recommended)
1. Install **Docker Desktop** (Windows/Mac) or **Docker Engine + Compose** (Linux).
2. Copy the environment template and update secrets:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` to set strong values for `JWT_SECRET_KEY`, `JWT_REFRESH_SECRET_KEY`, and `POSTGRES_PASSWORD`.
3. Start all services (PostgreSQL, Redis, FastAPI Backend, Next.js Frontend, Nginx):
   ```bash
   docker compose up --build
   ```
4. Open `http://localhost:3000` in your browser (or on Android Chrome, tap **Add to Home Screen** to install as a PWA).

## Option 2: Local Development (Without Docker)
### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Database Migrations (Alembic)
```bash
alembic -c database/migrations/alembic.ini upgrade head
```

## Verification & Tests
```bash
cd backend
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

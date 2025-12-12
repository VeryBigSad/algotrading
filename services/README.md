# Algotrading Web Panel

Phase 0 setup complete. Infrastructure bootstrapped.

## Structure

```
services/
├── backend/           # FastAPI + Backtrader
│   ├── app/
│   │   ├── models/    # SQLAlchemy models (users, positions, orders, strategies, timeseries)
│   │   ├── routers/   # API endpoints (placeholder)
│   │   ├── schemas/   # Pydantic schemas (placeholder)
│   │   ├── middleware/# Auth middleware (placeholder)
│   │   ├── trading/   # Backtrader engine (placeholder)
│   │   └── jobs/      # Scheduled jobs (placeholder)
│   ├── alembic/       # DB migrations
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/          # Next.js 14
│   ├── app/           # App router
│   ├── components/    # React components
│   ├── lib/           # Utils
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── .env
```

## What's Working

- [x] Docker Compose with postgres-main (port 5434), postgres-timeseries (port 5433)
- [x] Backend skeleton: FastAPI app with /health endpoint
- [x] Frontend skeleton: Next.js with Tailwind
- [x] Alembic setup for migrations
- [x] Database models defined
- [x] Environment configuration

## Running Locally

1. Start databases:
```bash
cd services
docker-compose up -d postgres-main postgres-timeseries
```

2. Run migrations (requires venv with deps):
```bash
cd services/backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
alembic upgrade head
```

3. Start backend:
```bash
cd services/backend
uvicorn app.main:app --reload
```

4. Start frontend:
```bash
cd services/frontend
npm install
npm run dev
```

## Docker Full Stack

```bash
docker-compose up -d
```

Backend: http://localhost:8000
Frontend: http://localhost:3000
Grafana: http://localhost:3001

## Notes

- Main postgres on port 5434 (5432 already in use)
- Timeseries postgres on port 5433
- .env has dummy tokens for testing only
- No initial migrations created yet (need alembic inside container or local venv)

## Next Phase

Phase 1: Auth (Telegram + JWT)
- Telegram bot setup
- JWT generation/validation
- Protected routes

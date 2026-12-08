# SIGNAL

SIGNAL is a technology and AI news intelligence platform. The repository currently contains the Figma-exported React/Vite frontend and the first backend foundation for the FastAPI/PostgreSQL implementation.

## Current phase

Phase 1 establishes the backend application boundary, configuration, database models, and `/health` endpoint. GDELT ingestion, migrations, article processing, and frontend API integration are intentionally separate follow-up phases.

## Frontend

```bash
pnpm install
pnpm dev
```

## Backend foundation

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy ..\\.env.example .env
uvicorn app.main:app --reload --port 8000
```

The backend expects PostgreSQL at the `DATABASE_URL` in `.env`. No GDELT API key is required. API documentation is available at `http://localhost:8000/docs` once the server is running.

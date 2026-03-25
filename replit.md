# Akinator Clone

A full-stack Akinator-style guessing game using a Next.js frontend and Python FastAPI backend.

## Architecture

This is a monorepo with two apps:

- **`akinator-clone/apps/web`** — Next.js 14 frontend (TypeScript, Tailwind CSS, Axios)
- **`akinator-clone/apps/api`** — Python FastAPI backend (SQLAlchemy, SQLite, Uvicorn)

## Running the App

Two workflows are configured:

1. **Start application** — Next.js frontend on port 5000 (webview)
   - Command: `cd /home/runner/workspace/akinator-clone/apps/web && npm run dev`

2. **Backend API** — FastAPI on port 8000 (console)
   - Command: `cd /home/runner/workspace/akinator-clone/apps/api && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Database

Uses SQLite stored at `/home/runner/workspace/akinator.db`. The database path is set in `apps/api/app/config.py` and can be overridden with the `DATABASE_URL` environment variable.

## Environment Variables

| Variable             | Default                                      | Description                    |
|----------------------|----------------------------------------------|--------------------------------|
| `DATABASE_URL`       | `sqlite:////home/runner/workspace/akinator.db` | SQLite or PostgreSQL URL       |
| `REDIS_URL`          | `redis://localhost:6379`                     | Redis URL (optional caching)   |
| `NEXT_PUBLIC_API_URL`| `http://localhost:8000`                      | API base URL for the frontend  |
| `ENVIRONMENT`        | `development`                                | Runtime environment            |
| `DEBUG`              | `false`                                      | Enable debug logging           |

## Key Files

- `akinator-clone/apps/api/app/config.py` — API settings/config
- `akinator-clone/apps/api/app/main.py` — FastAPI app entry point
- `akinator-clone/apps/web/next.config.js` — Next.js configuration
- `akinator-clone/apps/web/components/api.ts` — Frontend API client
- `akinator-clone/apps/web/components/GamePage.tsx` — Main game component

## Replit Adaptations Made

- Fixed SQLite database path from Windows path to `/home/runner/workspace/akinator.db`
- Set Next.js dev/start scripts to bind on `0.0.0.0:5000` for Replit proxy
- Added `Optional` import to `question_selector.py` (was missing, caused startup error)
- CORS set to allow all origins for cross-service communication

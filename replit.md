# Akinator Clone

A full-stack Akinator-style guessing game with a Next.js frontend and Python FastAPI backend.
150 characters (Vietnamese historical figures, international scientists, fictional characters) and 100 questions pre-loaded.

## Architecture

Monorepo with two apps:

- **`akinator-clone/apps/web`** — Next.js 14 frontend (TypeScript, Tailwind CSS + inline styles, Axios)
- **`akinator-clone/apps/api`** — Python FastAPI backend (SQLAlchemy, SQLite, Uvicorn)

## Running the App

Two workflows must both be running:

1. **Start application** — Next.js frontend on port 5000 (webview)
   - Command: `cd /home/runner/workspace/akinator-clone/apps/web && npm run dev`

2. **Backend API** — FastAPI on port 8000 (console)
   - Command: `cd /home/runner/workspace/akinator-clone/apps/api && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Database

SQLite at `/home/runner/workspace/akinator.db`. Seeded with 150 characters and 100 questions.
To re-seed: `cd akinator-clone/apps/api && python -m app.jobs.seed_data`

## Environment Variables

| Variable              | Default                                        | Description                      |
|-----------------------|------------------------------------------------|----------------------------------|
| `DATABASE_URL`        | `sqlite:////home/runner/workspace/akinator.db` | SQLite or PostgreSQL URL         |
| `NEXT_PUBLIC_API_URL` | auto-detected from `REPLIT_DEV_DOMAIN`         | API base URL for the frontend    |
| `ENVIRONMENT`         | `development`                                  | Runtime environment              |
| `DEBUG`               | `false`                                        | Enable debug logging             |

## Key Files

- `akinator-clone/apps/api/app/config.py` — API settings (database path, game settings)
- `akinator-clone/apps/api/app/services/game.py` — Game logic (start, answer, guess)
- `akinator-clone/apps/api/app/services/question_selector.py` — Question selection with conflict detection
- `akinator-clone/apps/api/app/schemas.py` — API schemas (includes `is_reconsideration` flag)
- `akinator-clone/apps/web/next.config.js` — API URL auto-detection for Replit
- `akinator-clone/apps/web/components/GamePage.tsx` — Main game component (all-in-one)
- `akinator-clone/apps/web/lib/api.ts` — Frontend API client

## Game Logic

- Each question is asked **at most once** (enforced by `_get_asked_questions` set)
- **Conflict detection**: if the next question contradicts a previous "yes" answer on mutually exclusive attributes (gender, is_real, is_alive, domain, entity_type), the previous question is shown again with a warning so the user can reconsider
- `is_reconsideration: true` is returned in both `QuestionResponse` and `GameAnswerResponse` when this happens
- Re-answers to the same question overwrite the existing answer record in the database

## Replit Adaptations

- Fixed SQLite path from Windows path to `/home/runner/workspace/akinator.db`
- Next.js dev/start on `0.0.0.0:5000`; API URL auto-set via `REPLIT_DEV_DOMAIN`
- Added missing `Optional` import to `question_selector.py`
- Fixed `_is_conflicting_question` (was missing) and `_find_conflicting_question` (was using invalid ORM fields)
- Fixed `start_game` to create `GameCandidate` records for all active characters
- CORS set to allow all origins

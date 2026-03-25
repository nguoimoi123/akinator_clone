# Akinator Clone MVP

A full-stack web application inspired by Akinator, where the system asks yes/no questions to guess a character. Built with Next.js, FastAPI, PostgreSQL, and Wikidata.

## Features

- **20 Questions Gameplay**: Interactive guessing game with 5 answer types
  - Yes (Có)
  - No (Không)
  - Probably (Có lẽ)
  - Probably not (Chắc là không)
  - Unknown (Không biết)

- **Smart Question Selection**: Uses information-gain heuristic to pick questions that best split candidates
- **Confidence-Based Guessing**: Makes a guess when confidence exceeds threshold or max questions reached
- **Gameplay Logging**: Records all questions and answers for tuning
- **Vietnamese UI**: Default language is Vietnamese with English fallbacks
- **Mock Wikidata Support**: Seeded with real historical figures and fictional characters
- **Open Data**: Uses only public Wikidata, Wikipedia, and mock data

## Architecture

### Tech Stack

- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **Backend**: FastAPI + SQLAlchemy + PostgreSQL
- **Database**: PostgreSQL (Docker)
- **Caching**: Redis (optional)
- **Ingestion**: Wikidata (with mock seed data for MVP)

### Directory Structure

```
akinator-clone/
├── apps/
│   ├── web/                    # Next.js frontend
│   │   ├── app/               # App router pages
│   │   ├── components/        # React components
│   │   └── lib/              # Utilities, API client, types
│   └── api/                   # FastAPI backend
│       ├── app/
│       │   ├── models/       # SQLAlchemy ORM models
│       │   ├── schemas.py    # Pydantic request/response DTOs
│       │   ├── repositories/ # Data access layer
│       │   ├── services/     # Business logic (scoring, questions)
│       │   ├── routes/       # API endpoints
│       │   ├── jobs/         # Data ingestion & seeding
│       │   ├── database.py   # DB connection & session
│       │   ├── config.py     # Settings
│       │   └── main.py       # FastAPI app
│       ├── requirements.txt
│       └── Dockerfile
├── data/
│   ├── seeds/                 # Sample data
│   └── mappings/             # Property mappings
├── docs/
│   ├── architecture.md
│   ├── ingestion.md
│   └── gameplay.md
├── docker-compose.yml
├── Makefile
└── README.md
```

### Data Flow

```
User Action
    ↓
Frontend (Next.js)
    ↓
FastAPI Backend
    ↓
Game Service {
  - Scoring Engine
  - Question Selector
  - Game State Management
}
    ↓
PostgreSQL Database
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.10+ (for local backend development)

### Option 1: Docker Compose (Recommended)

```bash
# Clone and navigate
cd akinator-clone

# Copy environment
cp .env.example .env

# Start all services
docker-compose up

# In another terminal, seed the database
docker-compose exec api python -m app.jobs.seed_data
```

Visit:

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Local Development

#### Backend Setup

```bash
cd apps/api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp ../../.env.example .env

# Run migrations (auto-created on startup)
python -m app.jobs.seed_data

# Start server
python -m uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
cd apps/web

# Install dependencies
npm install

# Start development server
npm run dev
```

## API Endpoints

### Game Routes

- `POST /api/game/start` - Start a new game
  - Response: `{ game_id, session_id, first_question, total_questions_available }`

- `POST /api/game/answer` - Answer a question
  - Body: `{ game_id, question_id, answer }`
  - Response: `{ question_count, next_question, top_candidates, ready_to_guess, total_candidates }`

- `POST /api/game/guess` - Make a guess
  - Query: `game_id`
  - Response: `{ character_id, character_name, confidence }`

- `POST /api/game/guess-feedback` - Record guess result
  - Body: `{ game_id, correct, correct_character_id }`

### Admin Routes

- `POST /api/admin/character` - Create character
- `GET /api/admin/character/{char_id}` - Get character details
- `POST /api/admin/reingest` - Trigger Wikidata ingestion

## Database Schema

### Core Tables

**characters**

- `id`, `external_id`, `name`, `slug`, `entity_type`, `domain`
- `description`, `wikidata_id`, `wikipedia_title`, `popularity_score`
- `is_active`, `created_at`, `updated_at`

**character_facts**

- `id`, `character_id`, `attribute_key`, `value_json`
- `confidence`, `source`, `source_ref`, `updated_at`

**questions**

- `id`, `attribute_key`, `operator`, `target_value`
- `text_vi`, `text_en`, `weight`, `enabled`

**games**

- `id`, `session_id`, `final_guess_id`, `guess_correct`
- `question_count`, `created_at`, `updated_at`

**game_answers**

- `id`, `game_id`, `question_id`, `answer`
- `candidate_count_before`, `candidate_count_after`, `created_at`

**game_candidates**

- `id`, `game_id`, `character_id`, `score`, `eliminated`
- `created_at`, `updated_at`

## Scoring Engine

The scoring system uses a log-score approach:

1. **Answer Weight**: Each answer type has a weight
   - `yes`: 1.0
   - `probably`: 0.5
   - `probably_not`: -0.5
   - `no`: -1.0
   - `unknown`: 0.1

2. **Fact Matching**: Check if character's fact matches the expected answer
   - Match: boost by `weight * evidence_boost * confidence`
   - No match: penalize by `weight * evidence_penalty`

3. **Normalization**: Scores are normalized to prevent overflow using softmax

4. **Confidence**: Top candidate confidence = top_score / (top_score + runner_up)

## Question Selector

The next question is selected using a composite heuristic:

```
question_score = information_gain × coverage × reliability × novelty_penalty
```

- **Information Gain**: How evenly does the question split candidates? (entropy-based)
- **Coverage**: What fraction of candidates have this attribute?
- **Reliability**: Average confidence of relevant facts
- **Novelty Penalty**: Reduce redundant questions as game progresses

## Taxonomy System

Internal attributes are normalized from Wikidata properties:

- `is_real` / `is_fictional` - Reality status
- `is_actor`, `is_musician`, `is_politician`, `is_athlete` - Occupations
- `gender` - Male/Female
- `nationality` - Country of origin
- `sport`, `team` - Sports-related
- `medium` - Book/Movie/Comic/Game
- `universe` - Fictional universe
- `birth_year`, `death_year` - Life dates

## Seeded Data

The MVP includes 8 pre-seeded characters:

### Real People

- Albert Einstein (physicist)
- Charles Darwin (naturalist)
- Marie Curie (physicist, female)
- Beethoven (musician)

### Fictional Characters

- Harry Potter (book, male)
- Batman (comic, male)
- Superman (comic, male)
- Sherlock Holmes (book, male)

## Development

### Running Tests

```bash
cd apps/api
pytest
```

### Adding New Characters

```python
# In apps/api/app/jobs/wikidata_ingestion.py
# Add to MOCK_CHARACTERS list or implement Wikidata API client
```

### Adding New Questions

```python
# In WikidataIngestionService.generate_questions()
# Add question dicts with attribute_key, operator, text_vi, text_en
```

### Generating Static Questions

```bash
cd apps/api
python -c "from app.jobs.wikidata_ingestion import WikidataIngestionService; from app.database import SessionLocal; db = SessionLocal(); WikidataIngestionService.generate_questions(db)"
```

## Future Enhancements

### Phase 2: External Data Sources

- [ ] Integrate TMDb for movies/actors
- [ ] Integrate IGDB for video game characters
- [ ] Live Wikidata API integration (instead of mock data)

### Phase 3: Advanced Features

- [ ] Multi-language support (Vietnamese, English, etc.)
- [ ] User accounts & game history
- [ ] Leaderboards
- [ ] Community character suggestions
- [ ] Admin dashboard

### Phase 4: ML & Tuning

- [ ] Question effectiveness tracking
- [ ] ML-based question suggestion
- [ ] Candidate scoring optimization
- [ ] A/B testing framework

## Performance Considerations

1. **Candidate Limiting**: Only keep top 50 candidates in memory per game
2. **Query Optimization**: Index on game_id, character_id, question_id
3. **Score Normalization**: Prevents floating-point overflow
4. **Lazy Loading**: Load questions on-demand, not all upfront

## Troubleshooting

### API Connection Errors

- Ensure backend is running: `docker-compose ps`
- Check `NEXT_PUBLIC_API_URL` in frontend env
- Backend logs: `docker-compose logs api`

### Database Errors

- Reset DB: `docker-compose down -v` then `docker-compose up`
- Reseed: `docker-compose exec api python -m app.jobs.seed_data`

### No Characters/Questions

- Verify seeding completed: `docker-compose logs api`
- Check database directly: `docker-compose exec postgres psql -U user -d akinator`

## License

MIT

## Contributing

Contributions welcome! Focus areas:

- Question quality and coverage
- Character dataset expansion
- UI/UX improvements
- Performance optimization

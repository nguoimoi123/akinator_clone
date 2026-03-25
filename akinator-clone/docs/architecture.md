# Architecture Overview

## System Design

The Akinator Clone is built using a layered, modular architecture designed for extensibility and maintainability.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontend Layer                              │
│  Next.js + React + TypeScript + Tailwind CSS                   │
│  ├─ GamePage: Main gameplay orchestrator                        │
│  ├─ QuestionCard: Question rendering & answer buttons          │
│  ├─ GuessCard: Character guess display                         │
│  └─ CandidateList: Top candidates progress                     │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/JSON
┌──────────────────────────▼──────────────────────────────────────┐
│                      API Layer                                  │
│  FastAPI + Pydantic + SQLAlchemy                               │
│  ├─ /api/game/start: Initialize game                           │
│  ├─ /api/game/answer: Process answer & get next question      │
│  ├─ /api/game/guess: Get final guess                           │
│  └─ /api/admin/*: Admin operations                             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                  Application Layer                              │
│  Services & Repositories (Business Logic)                      │
│  ├─ GameService: Orchestrates game flow                        │
│  ├─ ScoringEngine: Answer→Score updates                        │
│  ├─ QuestionSelector: Heuristic question selection             │
│  └─ Repositories: Data access abstraction                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                  Data Layer                                     │
│  PostgreSQL + SQLAlchemy ORM                                   │
│  ├─ Characters: 50+ people/fictional characters               │
│  ├─ Questions: 10+ generated questions                         │
│  ├─ Games: Game sessions & state                               │
│  └─ Facts: Normalized character attributes                     │
└──────────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend (Next.js)

**Key Components:**

1. **GamePage** (`components/GamePage.tsx`)
   - State manager for the entire game session
   - Phases: loading → question → guessing → result
   - Calls GameService through API client

2. **QuestionCard** (`components/QuestionCard.tsx`)
   - Displays current question in Vietnamese
   - 5 answer buttons with distinct colors
   - Disabled state during processing

3. **GuessCard** (`components/GuessCard.tsx`)
   - Shows AI's guess with confidence meter
   - Correct/Incorrect buttons for feedback
   - Initiates new game on result

4. **CandidateList** (`components/CandidateList.tsx`)
   - Shows top 5 remaining candidates
   - Real-time score visualization
   - Updates after each answer

**API Client** (`lib/api.ts`)

- Axios-based wrapper around FastAPI
- Methods: `start()`, `answer()`, `guess()`, `guessFeedback()`
- Error handling & request/response transformation

### Backend (FastAPI)

#### Routes Layer (`app/routes/`)

**game.py**

- `POST /start`: Initialize game with all active characters as candidates
- `POST /answer`: Process answer, update scores, select next question
- `POST /guess`: Trigger final guess based on top candidate
- `POST /guess-feedback`: Record correct/incorrect for learning

**admin.py**

- `POST /character`: Create new character (admin only)
- `GET /character/{id}`: Get character details
- `POST /reingest`: Trigger Wikidata re-ingestion

#### Services Layer (`app/services/`)

**GameService** (`game.py`)

- `start_game()`: Create game, initialize candidates with equal probability
- `get_next_question()`: Select best question via QuestionSelector
- `answer_question()`: Update scores, record log, check guess condition
- `make_guess()`: Return top candidate
- `_should_guess()`: Logic to decide if ready to guess (confidence or max questions)

**ScoringEngine** (`scoring.py`)

- `update_candidate_scores()`: Main scoring function
  - Iterates active candidates
  - Checks if fact matches question + answer combination
  - Applies weighted boost/penalty based on confidence
  - Normalizes scores (softmax)
- `_fact_matches_question()`: Determine if candidate fact supports answer
- `calculate_confidence()`: Ratio between top and runner-up scores

**QuestionSelector** (`question_selector.py`)

- `select_next_question()`: Information-gain heuristic
  - Scores all unanswered questions
  - Filters already-asked questions
  - Returns highest-scored question
- `_score_question()`: Composite scoring
  - Information gain (entropy of yes/no split)
  - Coverage (% of candidates with fact)
  - Reliability (average confidence of facts)
  - Novelty penalty (penalize repetition)

#### Repositories Layer (`app/repositories/`)

****init**.py** - Data access objects (DAOs)

- `CharacterRepository`: CRUD for characters
- `CharacterFactRepository`: Fact storage/retrieval
- `QuestionRepository`: Question management
- `GameRepository`: Game session tracking
- `GameAnswerRepository`: Answer logging
- `GameCandidateRepository`: Score management
- `AliasRepository`: Character aliases (names)

All repositories use SQLAlchemy for ORM operations and are dependency-injected.

#### Models Layer (`app/models/`)

**database.py** - SQLAlchemy ORM definitions

- `Character`: Main entity with domain (real/fiction) and type
- `CharacterFact`: Normalized attributes (e.g., is_actor=true)
- `Question`: Question text + evaluation logic
- `Game`: Session tracking with metadata
- `GameAnswer`: Every answer logged for learning
- `GameCandidate`: Runtime scoring for each character
- `Alias`: Character name variations

#### Jobs Layer (`app/jobs/`)

**taxonomy.py** - Normalization mapping

- `WikidataTaxonomyMapper`: Maps Wikidata properties → internal attributes
- Handles: occupation, gender, instance_of, birth/death, etc.
- Confidence scoring for each fact

**wikidata_ingestion.py** - Data ingestion

- `WikidataIngestionService.ingest_characters()`: Load characters + facts
- `WikidataIngestionService.generate_questions()`: Create questions from taxonomy
- MockCharacters dataset for MVP (8 seed characters with facts)

**seed_data.py** - Bootstrap script

- Creates tables (SQLAlchemy metadata)
- Calls ingestion service
- Generates questions
- Runnable as: `python -m app.jobs.seed_data`

### DATABASE Schema

**Characters Table**

```sql
id (PK)
external_id (unique)
name
slug (unique)
entity_type (person|fictional_character|work|team|organization)
domain (real|fiction|mixed)
description
wikidata_id (unique)
wikipedia_title
popularity_score (0.0-1.0)
is_active (bool)
created_at, updated_at (timestamps)
```

**Character_Facts Table**

```sql
id (PK)
character_id (FK)
attribute_key (is_real, is_actor, gender, etc.)
value_json (flexible JSON: {value: ..., extra: ...})
confidence (0.0-1.0)
source (wikidata_seed, tmdb, igdb, user, etc.)
source_ref (external reference ID)
updated_at (timestamp)
```

**Questions Table**

```sql
id (PK)
attribute_key (same as in character_facts)
operator (is|has|has_property|equals)
target_value (specific value if needed)
text_vi, text_en (localized text)
weight (1.0-2.0, question importance)
enabled (bool)
created_at (timestamp)
```

**Games Table**

```sql
id (PK)
session_id (unique, random UUID)
final_guess_id (FK → characters, nullable)
guess_correct (bool, nullable)
question_count (int)
created_at, updated_at (timestamps)
```

**Game_Answers Table**

```sql
id (PK)
game_id (FK)
question_id (FK)
answer (yes|no|probably|probably_not|unknown)
candidate_count_before, candidate_count_after (int)
created_at (timestamp)
```

**Game_Candidates Table**

```sql
id (PK)
game_id (FK)
character_id (FK)
score (0.0-1.0)
eliminated (bool, for optimization)
created_at, updated_at (timestamps)
```

## Gameplay Flow

### 1. Game Initialization

```
User clicks "Start Game"
    ↓
POST /api/game/start
    ↓
GameService.start_game(db):
  - Create Game record
  - Load all active characters from DB
  - Create GameCandidate for each with score = 1/total
  - Return game_id, first_question
    ↓
Frontend displays question + candidates list
```

### 2. Answer Processing

```
User clicks answer button (yes/no/etc)
    ↓
POST /api/game/answer { game_id, question_id, answer }
    ↓
GameService.answer_question():
  - Get active candidates
  - ScoringEngine.update_candidate_scores():
    * For each candidate:
      - Check if fact matches answer + question
      - Apply weighted score update
    * Normalize all scores
  - Record answer in GameAnswers table
  - Check if ready_to_guess via _should_guess()
    ↓
QuestionSelector.select_next_question() if not ready
    ↓
Return next_question || ready_to_guess=true
    ↓
Frontend either:
  - Shows next question, or
  - Shows "I'm ready to guess" button
```

### 3. Guessing

```
ready_to_guess == true
    ↓
User clicks "Guess" button
    ↓
POST /api/game/guess
    ↓
GameService.make_guess(db):
  - Get active candidates sorted by score (desc)
  - Return top candidate + confidence
    ↓
Frontend shows guess with confidence meter
```

### 4. Feedback

```
User clicks "Correct" or "Incorrect"
    ↓
POST /api/game/guess-feedback { game_id, correct }
    ↓
Record whether guess was right
    ↓
Reset: Start new game
```

## Extensibility Points

### Adding New Data Sources

1. **Create Adapter** in `app/jobs/`
   - E.g., `tmdb_ingestion.py`, `igdb_ingestion.py`
   - Implement fetch + normalize to `CharacterFact`

2. **Update Taxonomy** in `taxonomy.py`
   - Add new `AttributeKey` enum values
   - Add mapper methods for new properties

3. **Update Questions** generation
   - Add questions for new attributes
   - Localize to Vietnamese

### Tuning Scoring

Edit `ScoringEngine` in `services/scoring.py`:

- Adjust `ANSWER_WEIGHTS` for different impacts
- Change `EVIDENCE_HIT_BOOST` and `EVIDENCE_MISS_PENALTY`
- Modify `calculate_confidence()` threshold

### Tuning Question Selection

Edit `QuestionSelector` in `services/question_selector.py`:

- Adjust formula weights in `_score_question()`
- Modify coverage/reliability calculations
- Change information gain metric

### Adding New Answer Types

1. Update `AnswerType` enum in `schemas.py`
2. Add weight in `ScoringEngine.ANSWER_WEIGHTS`
3. Update `_fact_matches_question()` logic
4. Add button in `QuestionCard.tsx`

## Performance Characteristics

- **Game Initialization**: O(n) where n = active characters (load all into memory)
- **Answer Processing**: O(n) scoring + O(q) question selection, where q = total questions
- **Memory per Game**: ~100 GameCandidate records (limited to top 50)
- **DB Queries per Answer**: ~4-5 (select candidates, lookup facts, update scores, record answer)
- **Question Selection**: Single full scan (optimizable with indices on attribute_key)
- **Bottleneck**: Recalculating scores for all candidates each turn (could cache)

## Security

- CORS enabled for localhost (configurable)
- No authentication required for MVP (add in Phase 2)
- SQL injection prevention via SQLAlchemy ORM
- Input validation via Pydantic schemas

## Testing Strategy

### Unit Tests

- `test_scoring.py`: Score calculation & normalization
- `test_question_selector.py`: Heuristic scoring
- `test_taxonomy.py`: Normalization mapping

### Integration Tests

- `test_game_flow.py`: Full game loop (start → answer X 3 → guess)
- `test_api.py`: HTTP endpoints

### E2E Tests

- User starts game → answers 5 questions → system guesses correctly

Run: `make test`

# Contributing

## Development Workflow

### Setting Up Your Environment

#### Option 1: Docker (Recommended)

```bash
git clone <repo>
cd akinator-clone
docker-compose up
# Wait for services to start
docker-compose exec api python -m app.jobs.seed_data
```

#### Option 2: Local Development

On Windows:

```powershell
.\setup.bat
```

On macOS/Linux:

```bash
bash setup.sh
```

Then start services in separate terminals:

```bash
# Terminal 1: Backend
cd apps/api
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m uvicorn app.main:app --reload

# Terminal 2: Frontend
cd apps/web
npm run dev
```

### Code Style

- **Python**: PEP 8, use black for formatting

  ```bash
  pip install black
  black apps/api
  ```

- **TypeScript/React**: ESLint & Prettier
  ```bash
  cd apps/web
  npm run lint
  ```

### Testing

Backend tests:

```bash
cd apps/api
pytest
pytest --cov=app  # with coverage
```

### Git Workflow

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make changes and commit: `git commit -am "Add new feature"`
3. Push to origin: `git push origin feature/my-feature`
4. Create a Pull Request on GitHub/GitLab

## Areas to Contribute

### Easy (Good for Beginners)

- [ ] Add more seeded characters
- [ ] Create new questions
- [ ] Fix typos/documentation
- [ ] Add Vietnamese translations
- [ ] Improve UI styling

### Medium

- [ ] Add more comprehensive tests
- [ ] Optimize database queries
- [ ] Improve scoring algorithm
- [ ] Add caching layer
- [ ] Create admin dashboard UI

### Hard

- [ ] Integrate Wikidata API client
- [ ] Implement TMDb adapter
- [ ] Implement IGDB adapter
- [ ] Add user authentication
- [ ] Create ML-based question tuning

## Adding New Features

### Adding a New Character

Edit `apps/api/app/jobs/wikidata_ingestion.py`:

```python
MOCK_CHARACTERS = [
    # ... existing ...
    {
        "wikidata_id": "Q12345",
        "name": "Your Character",
        "entity_type": EntityType.PERSON,  # or FICTIONAL_CHARACTER
        "domain": Domain.REAL,  # or FICTION
        "wikipedia_title": "Your Character",
        "facts": [
            {"attribute_key": AttributeKey.IS_REAL, "value": True, "confidence": 1.0},
            # ... more facts ...
        ],
    },
]
```

### Adding a New Question

Edit the `WikidataIngestionService.generate_questions()` method:

```python
questions = [
    # ... existing ...
    {
        "attribute_key": AttributeKey.YOUR_NEW_ATTRIBUTE,
        "operator": "is",  # or "has", "has_property"
        "target_value": "expected_value",
        "text_vi": "Your question in Vietnamese?",
        "text_en": "Your question in English?",
        "weight": 1.2,  # Importance (1.0 = normal)
    },
]
```

### Adding a New Attribute

1. Add to `AttributeKey` enum in `apps/api/app/jobs/taxonomy.py`:

   ```python
   class AttributeKey(str, Enum):
       YOUR_NEW_ATTRIBUTE = "your_new_attribute"
   ```

2. Add mapping method in `WikidataTaxonomyMapper`:

   ```python
   @staticmethod
   def _normalize_your_property(value: Any) -> Optional[Dict[str, Any]]:
       return {
           "attribute_key": AttributeKey.YOUR_NEW_ATTRIBUTE,
           "value": processed_value,
           "confidence": 0.9,
       }
   ```

3. Create questions using this attribute

### Tuning the Scoring Algorithm

Edit `apps/api/app/services/scoring.py`:

```python
# Adjust answer weights
ANSWER_WEIGHTS = {
    AnswerType.YES: 1.5,  # More impact for yes answers
    AnswerType.PROBABLY: 0.5,
    # ...
}

# Adjust evidence boost/penalty
EVIDENCE_HIT_BOOST = 1.5  # More aggressive scoring
EVIDENCE_MISS_PENALTY = -1.0
```

### Tuning Question Selection

Edit `apps/api/app/services/question_selector.py`:

```python
# In _score_question():
def _score_question(self, ...):
    info_gain = ... * 2.0  # Weight info gain more heavily
    coverage = ... * 1.0
    reliability = ... * 0.5  # Weight reliability less
    novelty = ... * 1.5  # Penalize repetition more
    return info_gain * coverage * reliability * novelty
```

## Documentation

- Update [README.md](README.md) for major changes
- Update [docs/](docs/) for feature documentation
- Add docstrings to new functions/classes
- Comment complex logic

Example docstring:

```python
def score_question(question: Question, candidates: List[GameCandidate]) -> float:
    """
    Score a question based on information gain heuristic.

    Args:
        question: The question to score
        candidates: Active candidate characters

    Returns:
        Composite score 0.0-1.0 indicating question quality

    Note:
        Uses entropy-based information gain calculation.
    """
```

## Pull Request Guidelines

1. **Title**: Be clear and concise
   - ✅ "Add support for video game characters"
   - ❌ "Fix bugs"

2. **Description**: Explain what and why
   - What problem does it solve?
   - How does it solve it?
   - Any side effects or breaking changes?

3. **Tests**: Include relevant tests
   - Unit tests for new logic
   - Integration tests if API changes

4. **Documentation**: Update docs if needed
   - README changes
   - API signature changes
   - New user-facing features

## Running Checks Before PR

```bash
# Backend
cd apps/api
black --check app/
pytest
pytest --cov=app

# Frontend
cd apps/web
npm run lint
npm run build

# Docker build (if changed)
docker-compose build
```

## Common Issues

### Can't connect to database

```bash
# Check if postgres is running
docker-compose ps

# Rebuild containers
docker-compose down -v
docker-compose up --build
```

### Port already in use

```bash
# Change port in docker-compose.yml or .env
# Or kill existing process: lsof -i :8000
```

### Module import errors

```bash
# Reinstall packages
cd apps/api && pip install -r requirements.txt --force-reinstall
```

## Performance Profiling

```python
# Profile API endpoints
import cProfile
import pstats

pr = cProfile.Profile()
pr.enable()

# ... code to profile ...

pr.disable()
stats = pstats.Stats(pr)
stats.sort_stats('cumtime')
stats.print_stats(10)
```

## Questions?

- Check [docs/](docs/) for detailed guides
- Open an issue for bugs
- Open a discussion for questions
- See [README.md](README.md) for contact info

Thank you for contributing! 🙏

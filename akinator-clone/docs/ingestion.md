# Data Ingestion & Taxonomy

## Overview

The data ingestion pipeline transforms external sources (Wikidata, TMDb, IGDB, etc.) into a normalized internal representation.

## Taxonomy System

### Normalized Attributes

All character facts are normalized to a controlled set of attributes:

| Attribute       | Type   | Examples               | Source                 |
| --------------- | ------ | ---------------------- | ---------------------- |
| `is_real`       | bool   | true/false             | instance_of            |
| `is_fictional`  | bool   | true/false             | instance_of            |
| `is_actor`      | bool   | true/false             | occupation             |
| `is_musician`   | bool   | true/false             | occupation             |
| `is_politician` | bool   | true/false             | occupation             |
| `is_athlete`    | bool   | true/false             | occupation             |
| `gender`        | string | male/female            | gender property        |
| `nationality`   | string | country ID             | country property       |
| `occupation`    | string | job description        | occupation property    |
| `sport`         | string | sport ID               | sports property        |
| `team`          | string | team ID                | team property          |
| `medium`        | string | book/movie/comic/game  | inferred from universe |
| `universe`      | string | Harry Potter/DC/Marvel | inferred from work     |
| `birth_year`    | int    | 1879                   | birth date             |
| `death_year`    | int    | 1955                   | death date             |

### Mapping Process

```
Raw Wikidata Property
    ↓
WikidataTaxonomyMapper._normalize_*()
    ↓
Normalized Attribute {
  attribute_key: "is_actor",
  value: true,
  confidence: 0.9,
  source: "wikidata",
  source_ref: "P106=Q33999"
}
    ↓
CharacterFact table
```

## Wikidata Ingestion (MVP)

### Data Sources

**Primary**: Wikidata SPARQL API (disabled in MVP, uses mock data)
**Secondary**: Wikipedia (for descriptions & aliases)
**Mock Data**: 8 pre-seeded characters for immediate gameplay

### Mock Characters (Seed Data)

**Real People**:

1. Albert Einstein (Q159)
   - Occupation: physicist
   - Nationality: Germany
   - Birth: 1879, Death: 1955

2. Charles Darwin (Q34433)
   - Occupation: naturalist
   - Nationality: England
   - Birth: 1809, Death: 1882

3. Marie Curie (Q6115)
   - Gender: female
   - Occupation: physicist
   - Nationality: Poland
   - Birth: 1867, Death: 1934

4. Beethoven (Q355)
   - Occupation: musician
   - Nationality: Germany
   - Birth: 1770, Death: 1827

**Fictional Characters**: 5. Harry Potter (Q1860)

- is_fictional: true
- Gender: male
- Medium: book
- Universe: Harry Potter

6. Batman (Q712098)
   - is_fictional: true
   - Gender: male
   - Medium: comic
   - Universe: DC Comics

7. Superman (Q1371513)
   - is_fictional: true
   - Gender: male
   - Medium: comic
   - Universe: DC Comics

8. Sherlock Holmes (Q1234567)
   - is_fictional: true
   - Gender: male
   - Medium: book

### Ingestion Script

**Location**: `apps/api/app/jobs/wikidata_ingestion.py`

**Entry Point**: `WikidataIngestionService.ingest_characters(db, limit=20)`

**Process**:

```python
1. Get list of character sources (mock data in MVP)
2. For each character:
   a. Check if already exists (by wikidata_id)
   b. Create Character record
   c. Create Alias records (if applicable)
   d. Create CharacterFact records for each property
   e. Assign confidence based on source
```

**Run Command**:

```bash
# Docker
docker-compose exec api python -m app.jobs.seed_data

# Local
cd apps/api
python -m app.jobs.seed_data
```

### Confidence Scoring

Each fact has a confidence value (0.0-1.0) indicating reliability:

- `1.0` - Direct from Wikidata P-statement or highly trusted source
- `0.95` - Inferred from secondary source
- `0.9` - Inferred from occupation/sport properties
- `0.8` - User-provided or lower-confidence source
- `0.5-0.7` - Auxiliary or derived facts

**Used In**: ScoringEngine boosts/penalties are multiplied by confidence

## Future: Wikidata API Integration

### SPARQL Query Example

```sparql
SELECT ?item ?itemLabel ?occupation ?gender ?birth ?death
WHERE {
  ?item wdt:P31 wd:Q5.  # instance of human
  ?item wdt:P106 ?occupation.
  OPTIONAL { ?item wdt:P21 ?gender. }
  OPTIONAL { ?item wdt:P569 ?birth. }
  OPTIONAL { ?item wdt:P570 ?death. }
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en".
  }
}
LIMIT 1000
```

### Implementation Plan

1. Create `WikidataService` class
2. Implement SPARQL queries for common entity patterns
3. Cache results locally
4. Batch ingest on schedule
5. Update `WikidataTaxonomyMapper` as needed

### Rate Limiting

- Wikidata: 100 requests per minute
- Wikipedia: Standard API rate limits
- Batch requests in chunks of 50

## Future: TMDb Integration

### Adapter Path

**Location**: `apps/api/app/jobs/tmdb_ingestion.py`

**Character Types**:

- Movie actors
- TV show characters
- Directors/producers

**Properties to Normalize**:

- birth_date → birth_year
- gender
- known_for → occupation
- birthday → nationality (partial)

### Setup

```python
# tmdb_ingestion.py
class TMDbIngestService:
    API_KEY = os.getenv("TMDB_API_KEY")
    BASE_URL = "https://api.themoviedb.org/3"

    @staticmethod
    def ingest_actors(limit=100):
        # Fetch popular actors
        # Normalize to CharacterFact
        # Store with source="tmdb"
```

## Future: IGDB Integration

### Adapter Path

**Location**: `apps/api/app/jobs/igdb_ingestion.py`

**Character Types**:

- Video game characters
- Game developers
- Voice actors in games

**Properties to Normalize**:

- gender
- franchise → universe
- first_release_date → year
- platforms → medium

### Setup

```python
# igdb_ingestion.py
class IGDBIngestService:
    API_KEY = os.getenv("IGDB_CLIENT_ID")
    ACCESS_TOKEN = os.getenv("IGDB_ACCESS_TOKEN")

    @staticmethod
    def ingest_game_characters(limit=100):
        # Query IGDB
        # Normalize to CharacterFact
        # Store with source="igdb"
```

## Question Generation

### Automatic Question Generation

Questions are derived from the taxonomy attributes. When new attributes are added, new questions can be generated automatically.

**Location**: `WikidataIngestionService.generate_questions(db)`

**Question Structure**:

```python
{
    "attribute_key": "is_actor",
    "operator": "has",
    "target_value": "true",
    "text_vi": "Người này là diễn viên?",
    "text_en": "Is this an actor?",
    "weight": 1.2,  # Importance in decision trees
}
```

**Operators**:

- `is` - Exact match (e.g., gender = male)
- `has` - Boolean property (e.g., is_actor = true)
- `has_property` - Complex match
- `in_range` - Date range match (future)

### Quality Metrics

Questions are scored on:

- **Coverage**: In how many games has this question been asked?
- **Effectiveness**: Did it split candidates well?
- **Reliability**: Do characters with matching facts usually match the answer?

**Usage**: Track metrics in `game_answers` and adjust weights over time.

## Character Management

### Adding Characters Manually

```bash
curl -X POST http://localhost:8000/api/admin/character \
  -H "Content-Type: application/json" \
  -d '{
    "external_id": "custom_1",
    "name": "Jane Austen",
    "slug": "jane-austen",
    "entity_type": "person",
    "domain": "real",
    "wikidata_id": "Q36322",
    "wikipedia_title": "Jane Austen"
  }'
```

### Bulk Import

```python
# Create script: apps/api/app/jobs/bulk_import.py
import csv
from app.repositories import CharacterRepository

with open('characters.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        CharacterRepository.create(db, CharacterCreate(**row))
```

### Updating Facts

```python
# UpdateCharacterFact
from app.repositories import CharacterFactRepository

fact = CharacterFactRepository.get_by_character_and_attribute(
    db, char_id, "gender"
)
if fact:
    fact.value_json = {"value": "female"}
    fact.updated_at = datetime.utcnow()
    db.commit()
```

## Data Quality

### Validation Rules

1. **Characters**:
   - `name` is required and non-empty
   - `slug` is unique and lowercase alphanumeric
   - `external_id` is unique per dataset
   - `entity_type` must be valid enum

2. **Facts**:
   - `attribute_key` must match defined taxonomy
   - `value_json` matches expected type
   - `confidence` is 0.0-1.0
   - `source` should be documented

3. **Questions**:
   - `text_vi` and `text_en` are non-empty
   - `attribute_key` exists in taxonomy
   - `weight` is > 0

### Error Handling

```python
# In ingestion services
try:
    char = CharacterRepository.create(db, char_data)
except IntegrityError as e:
    logger.warning(f"Duplicate character: {char_data['slug']}")
except ValueError as e:
    logger.error(f"Invalid data: {e}")
```

## Performance Considerations

### Database Indices

Recommended indices:

```sql
CREATE INDEX idx_character_wikidata ON characters(wikidata_id);
CREATE INDEX idx_character_slug ON characters(slug);
CREATE INDEX idx_fact_character ON character_facts(character_id);
CREATE INDEX idx_fact_attribute ON character_facts(attribute_key);
CREATE INDEX idx_game_session ON games(session_id);
CREATE INDEX idx_candidate_game ON game_candidates(game_id);
```

### Caching

- Cache character list in Redis after ingestion
- Invalidate cache when new characters added
- TTL: 1 hour

## Monitoring

Track ingestion quality:

- Total characters imported
- Facts per character (avg)
- Confidence distribution
- Coverage by attribute

## Rollback & Recovery

```bash
# If ingestion fails, rollback DB
docker-compose down -v  # Remove all data
docker-compose up
docker-compose exec api python -m app.jobs.seed_data  # Re-seed
```

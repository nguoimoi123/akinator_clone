# Gameplay Guide

## Overview

Akinator Clone is a 20-questions style game where the AI tries to guess a character you're thinking of by asking yes/no questions.

## How to Play

### Starting a Game

1. Go to http://localhost:3000
2. Click "Start Game"
3. Think of a real person or fictional character
4. The AI will ask you questions

### Answering Questions

The AI supports 5 answer types (in Vietnamese):

| Button | Vietnamese    | English      | Meaning                 |
| ------ | ------------- | ------------ | ----------------------- |
| ✓      | Có            | Yes          | Yes, definitely true    |
| ✗      | Không         | No           | No, definitely false    |
| ~      | Có lẽ         | Probably     | Probably true (70-80%)  |
| ~      | Chắc là không | Probably not | Probably false (20-30%) |
| ?      | Không biết    | Unknown      | You don't know          |

### Game Flow

1. **Question Phase** (Questions 1-20)
   - AI asks a question
   - You select one of 5 answers
   - AI processes your answer
   - Top 5 candidates update with new scores
   - Repeat until guessing condition met

2. **Guessing Phase**
   - When confidence is high (>70%) or after 20 questions
   - AI shows its guess with confidence meter
   - "Correct!" or "Try Again"

3. **Feedback Phase**
   - You tell AI if correct or not
   - AI records feedback for learning
   - Game resets for next round

## Example Game

```
Start: 50 candidates (Albert, Batman, Beethoven, etc.)

Q1: "Is this a real person?"
You: Yes (✓)
After: 25 candidates (filtered to real people)
Top: Einstein (85%), Darwin (75%), Curie (72%)

Q2: "Is this a male?"
You: Yes (✓)
After: 15 candidates (filtered to real male people)
Top: Einstein (92%), Darwin (85%)

Q3: "Is this a scientist?"
You: Yes (✓)
After: 8 candidates
Top: Einstein (97%), Darwin (90%)

Q4: "Did this person die in the 20th century?"
You: Yes (✓)
After: 3 candidates
Top: Einstein (99%), Darwin (92%)

[Confidence > 70%, AI is ready to guess]

Guess: "Albert Einstein"
Confidence: 99%

You: "Correct!"
```

## Scoring System Explained

### How Scores Update

Each answer adjusts the score for each candidate:

```
For each answer:
  For each candidate:
    If candidate HAS the expected attribute:
      Score += answer_weight × fact_confidence
    Else:
      Score -= answer_weight × fact_confidence

Normalize scores (max = 1.0)
```

### Answer Weights

- **Yes (✓)**: +1.0 - Strong positive evidence
- **Probably (Có lẽ)**: +0.5 - Weak positive evidence
- **Probably not (Chắc là không)**: -0.5 - Weak negative evidence
- **No (✗)**: -1.0 - Strong negative evidence
- **Unknown (?)**: +0.1 - Nearly neutral

### Example Score Update

```
Question: "Is this a scientist?"
Candidates:
  - Einstein (is_scientist fact with confidence 1.0)
  - Beethoven (no is_scientist fact)
  - Batman (fictional, no is_scientist fact)

Your answer: Yes (✓)

Scores:
  Einstein: +1.0 × 1.0 = +1.0 → 99%
  Beethoven: -1.0 × 0.5 = -0.5 → 20%
  Batman: -1.0 × 0.1 = -0.1 → 5%
```

## Question Selection Strategy

The AI picks the "best" next question using this formula:

```
question_score = information_gain × coverage × reliability × novelty_penalty
```

### Information Gain

How well does a question split remaining candidates?

- Perfect 50/50 split: 1.0
- All same answer: 0.1

Example:

- "Is this a real person?" (50 real, 30 fictional) → Good split
- "Is this left-handed?" (45 yes, 35 no) → Good split
- "Is this a character starting with A?" (only 2 match) → Bad split

### Coverage

What % of remaining candidates have this attribute?

- 100% of candidates have gender fact → Good coverage
- Only 5% of characters have birthplace → Bad coverage

### Reliability

How confident are the facts about this attribute?

- Wikipedia birthdate: 0.95 confidence = good
- User-provided detail: 0.6 confidence = ok

### Novelty Penalty

Newer questions in the game avoid repeating earlier questions

- Q1-Q3: Penalty = 0.9 (low penalty, ask broad questions)
- Q10-Q15: Penalty = 0.7 (higher penalty, avoid repeating)
- Q20: Penalty = 0.5 (high penalty, ask very specific)

## Guessing Strategy

The AI guesses when:

**Condition 1**: Confidence ≥ 70%

```
confidence = top_score / (top_score + runner_up_score)
```

**Condition 2**: Reached 20 questions (max)

**Condition 3**: Only 1 candidate left

## Confidence Meter

The green bar shows how sure the AI is:

- **90-99%**: Very confident (usually correct)
- **70-89%**: Confident (usually correct)
- **50-69%**: Uncertain (might be wrong)
- **<50%**: Very uncertain (likely wrong)

## Troubleshooting

### AI Keeps Guessing Wrong

- Be more specific in answers
- Use "Probably not" instead of "No" for borderline cases
- Give accurate answers to all questions

### AI Asks Bad Questions

- Could be testing less common attributes
- Expected behavior for rare combinations
- Will improve as more data is added

### AI Doesn't Know Enough About My Character

This happens when:

- Character is very new/unknown
- Character is from a niche domain
- Not enough data about this character

Future: "Teach Me" flow will let you add new characters.

## Statistics

Currently the AI knows about:

- **8 characters** (4 real, 4 fictional)
- **10+ questions** about various attributes
- **75+ facts** across all characters

As the database grows, accuracy improves!

## Advanced Tips

### Playing Strategically

1. **Pick distinctive characters** - Unique attributes = easier guess
   - Good: Albert Einstein (specific scientist, specific era)
   - Hard: Generic character with common traits

2. **Answer honestly** - If you lie, the AI can't learn
   - The scoring depends on you giving accurate feedback

3. **Give specific answers** - Use "Probably" for edge cases
   - "Is this a musician?" → Use "Probably" if they do music as side activity

### For Developers: Game Tuning

Edit these to tune gameplay:

```python
# apps/api/app/config.py
GUESS_CONFIDENCE_THRESHOLD = 0.7  # Lower = guess sooner
MAX_QUESTIONS_BEFORE_GUESS = 20   # Fewer = limit rounds
DEFAULT_CANDIDATES_LIMIT = 50     # Fewer = faster, less accurate
TOP_CANDIDATES_TO_SHOW = 5        # UI candidate list size
```

```python
# apps/api/app/services/scoring.py
ANSWER_WEIGHTS = {
    "yes": 1.0,
    "probably": 0.5,
    "probably_not": -0.5,
    "no": -1.0,
    "unknown": 0.1,
}
# Adjust to change how much each answer impacts scores
```

```python
# apps/api/app/services/question_selector.py
# In _score_question():
# Adjust formula weights to favor different question types
```

## Community Features (Future)

- Vote on question quality
- Suggest new characters
- Challenge mode (guess in fewer questions)
- Leaderboard
- Custom character categories

## See Also

- [Architecture](architecture.md) - System design
- [Ingestion](ingestion.md) - How data is loaded
- [README](../README.md) - Setup and API reference

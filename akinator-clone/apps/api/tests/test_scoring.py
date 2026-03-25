import pytest
from app.services.scoring import ScoringEngine
from app.schemas import AnswerType
from app.repositories import CharacterFactRepository, QuestionRepository


def test_update_candidate_scores(db, test_game, test_character):
    """Test score updating."""
    from app.repositories import GameCandidateRepository

    # Create a fact for the character
    CharacterFactRepository.create(
        db,
        test_character.id,
        "is_real",
        {"value": True},
        source="test",
        confidence=1.0,
    )

    # Create a question
    question = QuestionRepository.create(
        db,
        "is_real",
        "is",
        "Test Question VI",
        "Test Question EN",
        target_value="true",
    )

    # Update scores for 'yes' answer
    updates = ScoringEngine.update_candidate_scores(
        db, test_game.id, question.id, AnswerType.YES
    )

    # Check that scores were updated
    assert len(updates) > 0

    # Verify the candidate score increased
    candidates = GameCandidateRepository.get_active_by_game(db, test_game.id)
    assert candidates[0].score > 0


def test_calculate_confidence():
    """Test confidence calculation."""
    confidence = ScoringEngine.calculate_confidence(0.8, 0.2)
    assert 0.7 <= confidence <= 1.0

    # Runner-up = 0 means max confidence
    confidence = ScoringEngine.calculate_confidence(0.9, 0.0)
    assert confidence == 0.95


def test_answer_weighting():
    """Test that different answers have different weights."""
    assert ScoringEngine.ANSWER_WEIGHTS[AnswerType.YES] > ScoringEngine.ANSWER_WEIGHTS[AnswerType.PROBABLY]
    assert ScoringEngine.ANSWER_WEIGHTS[AnswerType.PROBABLY] > ScoringEngine.ANSWER_WEIGHTS[AnswerType.UNKNOWN]
    assert ScoringEngine.ANSWER_WEIGHTS[AnswerType.UNKNOWN] > ScoringEngine.ANSWER_WEIGHTS[AnswerType.PROBABLY_NOT]

import pytest
from app.services.question_selector import QuestionSelector
from app.repositories import QuestionRepository, CharacterFactRepository, GameCandidateRepository


def test_select_next_question(db, test_game, test_character):
    """Test question selection."""
    # Create some questions
    q1 = QuestionRepository.create(
        db, "is_real", "is", "Q1 VI", "Q1 EN", target_value="true", weight=1.0
    )
    q2 = QuestionRepository.create(
        db, "gender", "is", "Q2 VI", "Q2 EN", target_value="male", weight=1.0
    )

    # Create facts
    CharacterFactRepository.create(
        db, test_character.id, "is_real", {"value": True}, "test", 1.0
    )
    CharacterFactRepository.create(
        db, test_character.id, "gender", {"value": "male"}, "test", 1.0
    )

    # Select next question
    question = QuestionSelector.select_next_question(db, test_game.id)
    assert question is not None
    assert question.id in [q1.id, q2.id]


def test_information_gain_calculation(db, test_character):
    """Test information gain calculation."""
    from app.models.database import GameCandidate, Question

    question = QuestionRepository.create(
        db, "is_real", "is", "Q VI", "Q EN", target_value="true"
    )

    # Create candidates
    candidates = [
        GameCandidate(character_id=test_character.id, score=1.0, eliminated=False)
    ]

    gain = QuestionSelector._calculate_information_gain(db, question, candidates)
    assert 0 <= gain <= 1.0

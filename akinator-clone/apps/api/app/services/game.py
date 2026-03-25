import uuid
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.database import Character, GameCandidate
from app.repositories import (
    GameRepository,
    GameCandidateRepository,
    GameAnswerRepository,
    CharacterRepository,
    QuestionRepository,
)
from app.services.scoring import ScoringEngine
from app.services.question_selector import QuestionSelector
from app.schemas import AnswerType
from app.config import settings


class GameService:
    @staticmethod
    def start_game(db: Session, user_id: Optional[str] = None) -> Tuple[int, str]:
        """
        Initialize a new game with all active characters as candidates.
        Returns: (game_id, first_question_id)
        """
        session_id = str(uuid.uuid4())
        game = GameRepository.create(db, session_id)

        # Load all active characters
        all_characters = CharacterRepository.get_all_active(
            db, limit=settings.DEFAULT_CANDIDATES_LIMIT
        )
        return game.id, session_id

    @staticmethod
    def get_next_question(db: Session, game_id: int):
        """Get the next question for the game."""
        game = GameRepository.get_by_id(db, game_id)
        if not game:
            return None

        question = QuestionSelector.select_next_question(db, game_id)
        return question

    @staticmethod
    def answer_question(
        db: Session, game_id: int, question_id: int, answer: AnswerType
    ) -> Tuple[Optional[object], int, bool]:
        """
        Process an answer.
        Returns: (next_question, active_candidate_count, ready_to_guess)
        """
        game = GameRepository.get_by_id(db, game_id)
        if not game:
            return None, 0, False

        # Count before
        candidates_before = len(GameCandidateRepository.get_active_by_game(db, game_id))

        # Update scores
        ScoringEngine.update_candidate_scores(db, game_id, question_id, answer)

        # Record answer
        candidates_after = len(GameCandidateRepository.get_active_by_game(db, game_id))
        GameAnswerRepository.create(
            db, game.id, question_id, answer.value, candidates_before, candidates_after
        )

        game.question_count += 1
        db.commit()

        # Determine if ready to guess
        ready = GameService._should_guess(db, game_id, game.question_count)

        # Get next question if not ready
        next_question = None
        if not ready:
            next_question = QuestionSelector.select_next_question(db, game_id)

        return next_question, candidates_after, ready

    @staticmethod
    def get_top_candidates(
        db: Session, game_id: int, limit: int = None
    ) -> List[Tuple[Character, float]]:
        """Get top candidate characters with scores."""
        limit = limit or settings.TOP_CANDIDATES_TO_SHOW
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)[:limit]

        result = []
        for cand in candidates:
            char = CharacterRepository.get_by_id(db, cand.character_id)
            if char:
                result.append((char, cand.score))

        return result

    @staticmethod
    def make_guess(db: Session, game_id: int) -> Optional[Character]:
        """Make a guess based on top candidate."""
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        if not candidates:
            return None

        top = candidates[0]
        char = CharacterRepository.get_by_id(db, top.character_id)

        if char:
            GameRepository.update_guess(db, game_id, char.id)

        return char

    @staticmethod
    def record_guess_feedback(
        db: Session, game_id: int, correct: bool, correct_character_id: Optional[int] = None
    ):
        """Record whether the guess was correct."""
        game = GameRepository.get_by_id(db, game_id)
        if game:
            game.guess_correct = correct
            db.commit()

    @staticmethod
    def _should_guess(db: Session, game_id: int, question_count: int) -> bool:
        """Determine if we should make a guess."""
        if question_count >= settings.MAX_QUESTIONS_BEFORE_GUESS:
            return True

        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        if not candidates:
            return True

        if len(candidates) <= 1:
            return True

        # Check confidence
        top = candidates[0]
        runner_up = candidates[1] if len(candidates) > 1 else None
        confidence = ScoringEngine.calculate_confidence(
            top.score, runner_up.score if runner_up else 0.0
        )

        return confidence >= settings.GUESS_CONFIDENCE_THRESHOLD

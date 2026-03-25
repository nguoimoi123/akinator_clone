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
        Returns: (game_id, session_id)
        """
        session_id = str(uuid.uuid4())
        game = GameRepository.create(db, session_id)

        # Load all active characters and register them as candidates
        all_characters = CharacterRepository.get_all_active(
            db, limit=settings.DEFAULT_CANDIDATES_LIMIT
        )
        for char in all_characters:
            GameCandidateRepository.create(db, game.id, char.id, score=0.0)

        return game.id, session_id

    @staticmethod
    def get_next_question(db: Session, game_id: int) -> Tuple[Optional[object], bool]:
        """
        Get the next question for the game.
        Returns (question, is_reconsideration).
        """
        game = GameRepository.get_by_id(db, game_id)
        if not game:
            return None, False

        question, is_reconsideration = QuestionSelector.select_next_question(db, game_id)
        return question, is_reconsideration

    @staticmethod
    def answer_question(
        db: Session, game_id: int, question_id: int, answer: AnswerType
    ) -> Tuple[Optional[object], bool, int, bool]:
        """
        Process an answer.
        Returns: (next_question, is_reconsideration, active_candidate_count, ready_to_guess)
        """
        game = GameRepository.get_by_id(db, game_id)
        if not game:
            return None, False, 0, False

        candidates_before = len(GameCandidateRepository.get_active_by_game(db, game_id))

        # Update scores based on this answer
        ScoringEngine.update_candidate_scores(db, game_id, question_id, answer)

        candidates_after = len(GameCandidateRepository.get_active_by_game(db, game_id))

        # Record or overwrite answer for this question
        existing_answers = GameAnswerRepository.get_by_game(db, game_id)
        already_answered = next((a for a in existing_answers if a.question_id == question_id), None)

        if already_answered:
            # Update the existing answer (reconsideration)
            already_answered.answer = answer.value
            already_answered.candidate_count_after = candidates_after
            db.commit()
        else:
            GameAnswerRepository.create(
                db, game.id, question_id, answer.value, candidates_before, candidates_after
            )

        game.question_count += 1
        db.commit()

        # Determine if ready to guess
        ready = GameService._should_guess(db, game_id, game.question_count)

        # Get next question if not ready
        next_question, is_reconsideration = None, False
        if not ready:
            next_question, is_reconsideration = QuestionSelector.select_next_question(db, game_id)

        return next_question, is_reconsideration, candidates_after, ready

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

        top = candidates[0]
        runner_up = candidates[1] if len(candidates) > 1 else None
        confidence = ScoringEngine.calculate_confidence(
            top.score, runner_up.score if runner_up else 0.0
        )

        return confidence >= settings.GUESS_CONFIDENCE_THRESHOLD

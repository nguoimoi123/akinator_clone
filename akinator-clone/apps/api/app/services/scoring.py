import math
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.database import GameCandidate, Game, Question, CharacterFact
from app.schemas import AnswerType
from app.repositories import (
    GameCandidateRepository,
    GameAnswerRepository,
    CharacterFactRepository,
    QuestionRepository,
)


class ScoringEngine:
    """
    Scoring engine using a log-score approach.
    - yes: +log(P(evidence|match))
    - no: +log(P(evidence|no-match))
    - probably: weaker updates
    - probably_not: even weaker updates
    - unknown: minimal update
    """

    ANSWER_WEIGHTS = {
        AnswerType.YES: 1.0,
        AnswerType.PROBABLY: 0.5,
        AnswerType.PROBABLY_NOT: -0.5,
        AnswerType.NO: -1.0,
        AnswerType.UNKNOWN: 0.1,
    }

    EVIDENCE_HIT_BOOST = 1.0
    EVIDENCE_MISS_PENALTY = -0.8

    @staticmethod
    def update_candidate_scores(
        db: Session,
        game_id: int,
        question_id: int,
        answer: AnswerType,
    ) -> Dict[int, float]:
        """
        Update candidate scores based on answer.
        Returns dict of {character_id: new_score}
        """
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        question = QuestionRepository.get_by_id(db, question_id)

        if not question:
            return {}

        weight = ScoringEngine.ANSWER_WEIGHTS.get(answer, 0.1)
        updates = {}

        for candidate in candidates:
            fact = CharacterFactRepository.get_by_character_and_attribute(
                db, candidate.character_id, question.attribute_key
            )

            if fact and ScoringEngine._fact_matches_question(fact, question, answer):
                # Evidence matches the answer
                boost = weight * ScoringEngine.EVIDENCE_HIT_BOOST * fact.confidence
                updates[candidate.id] = candidate.score + boost
            else:
                # Evidence doesn't match or missing
                penalty = weight * ScoringEngine.EVIDENCE_MISS_PENALTY
                updates[candidate.id] = candidate.score + penalty

        # Normalize scores and persist
        ScoringEngine._normalize_and_persist(db, updates)
        return updates

    @staticmethod
    def _fact_matches_question(
        fact: CharacterFact, question: Question, answer: AnswerType
    ) -> bool:
        """Check if a fact supports the expected answer."""
        value = fact.value_json
        target = question.target_value

        if not isinstance(value, dict):
            return False

        fact_value = value.get("value")
        is_match = (fact_value == target)

        if question.operator == "has":
            # For "has" questions (e.g., "is musician?")
            if answer in [AnswerType.YES, AnswerType.PROBABLY]:
                return is_match
            elif answer in [AnswerType.NO, AnswerType.PROBABLY_NOT]:
                return not is_match
            else:  # UNKNOWN
                return True  # Neutral

        elif question.operator == "is":
            # For "is" questions (e.g., "is male?")
            if answer in [AnswerType.YES, AnswerType.PROBABLY]:
                return is_match
            elif answer in [AnswerType.NO, AnswerType.PROBABLY_NOT]:
                return not is_match
            else:  # UNKNOWN
                return True  # Neutral

        elif question.operator in ["before", "after"]:
            # For range questions (e.g., "born before 1800?")
            try:
                fact_num = float(fact_value)
                target_num = float(target)
                if question.operator == "before":
                    expected = (fact_num < target_num)
                else:  # after
                    expected = (fact_num > target_num)

                if answer in [AnswerType.YES, AnswerType.PROBABLY]:
                    return expected
                elif answer in [AnswerType.NO, AnswerType.PROBABLY_NOT]:
                    return not expected
                else:  # UNKNOWN
                    return True
            except (ValueError, TypeError):
                return False

        return False

    @staticmethod
    def _normalize_and_persist(db: Session, updates: Dict[int, float]):
        """Normalize scores to prevent overflow and persist."""
        if not updates:
            return

        scores = list(updates.values())
        if not scores:
            return

        max_score = max(scores)
        if max_score == 0:
            for cand_id in updates:
                GameCandidateRepository.update_score(db, cand_id, 0.0)
            return

        # Convert to probability-like scores using softmax
        for cand_id, score in updates.items():
            normalized = score / max_score if max_score > 0 else 0.0
            GameCandidateRepository.update_score(db, cand_id, max(0.0, normalized))

    @staticmethod
    def calculate_confidence(top_candidate_score: float, runner_up_score: float) -> float:
        """Calculate confidence as a ratio."""
        if top_candidate_score == 0:
            return 0.0
        if runner_up_score == 0:
            return 0.95
        return min(0.95, top_candidate_score / (top_candidate_score + runner_up_score))

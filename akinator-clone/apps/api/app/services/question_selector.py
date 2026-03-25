import math
from typing import List, Dict, Set, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.database import GameCandidate, Question, CharacterFact
from app.repositories import (
    GameCandidateRepository,
    GameAnswerRepository,
    QuestionRepository,
    CharacterFactRepository,
)


class QuestionSelector:
    """
    Select next question using information gain heuristic.
    Score = information_gain * coverage * reliability * (1 - novelty_penalty)
    Returns a tuple of (question, is_reconsideration).
    """

    @staticmethod
    def select_next_question(
        db: Session, game_id: int, max_questions: int = 20
    ) -> Tuple[Optional[Question], bool]:
        """
        Select the next best question for the game.
        Returns (question, is_reconsideration):
          - is_reconsideration=True means this question was already answered but conflicts
            with the next logical question, so the user should revisit it.
        """
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        if not candidates:
            return None, False

        # Get already-asked questions and their answers
        asked_questions = QuestionSelector._get_asked_questions(db, game_id)
        previous_answers = QuestionSelector._get_previous_answers(db, game_id)

        # Preload all character facts for candidates to avoid N+1 queries
        candidate_ids = [c.character_id for c in candidates]
        all_facts = db.query(CharacterFact).filter(
            CharacterFact.character_id.in_(candidate_ids)
        ).all()

        # Group facts by character_id and attribute_key
        facts_by_char_attr = {}
        for fact in all_facts:
            key = (fact.character_id, fact.attribute_key)
            facts_by_char_attr[key] = fact

        # Score all available questions
        all_questions = QuestionRepository.get_all_enabled(db)
        scored_questions = []

        for q in all_questions:
            if q.id in asked_questions:
                continue

            # Check for conflicts with previous answers
            conflicting_key = QuestionSelector._is_conflicting_question(q, previous_answers)
            if conflicting_key:
                prev_q = QuestionSelector._find_conflicting_question(db, conflicting_key, asked_questions)
                if prev_q:
                    return prev_q, True
                continue

            score = QuestionSelector._score_question(
                q, candidates, facts_by_char_attr, len(asked_questions), max_questions
            )
            scored_questions.append((q, score))

        # Return highest-scored question
        if scored_questions:
            scored_questions.sort(key=lambda x: x[1], reverse=True)
            return scored_questions[0][0], False

        # Fallback: return any unanswered question
        unanswered = [q for q in all_questions if q.id not in asked_questions]
        if unanswered:
            unanswered.sort(key=lambda q: q.id)
            return unanswered[0], False

        return None, False

    # Attributes where values are mutually exclusive (e.g. a person can only have one gender)
    MUTUALLY_EXCLUSIVE_ATTRIBUTES = {"gender", "is_real", "is_alive", "domain", "entity_type"}

    @staticmethod
    def _is_conflicting_question(question: Question, previous_answers: Dict[str, str]) -> Optional[str]:
        """
        Check if a question conflicts with previous answers.
        Returns the key of the conflicting previous answer, or None if no conflict.
        Only checks attributes where values are mutually exclusive.
        A conflict occurs when: user said YES to attribute=value1, and we now want
        to ask about attribute=value2 (a different, incompatible value).
        """
        if question.attribute_key not in QuestionSelector.MUTUALLY_EXCLUSIVE_ATTRIBUTES:
            return None
        for prev_key, prev_answer in previous_answers.items():
            prev_attr, prev_value = prev_key.split(":", 1)
            if (question.attribute_key == prev_attr
                    and str(question.target_value or "") != prev_value
                    and prev_answer in ("yes", "probably")):
                return prev_key
        return None

    @staticmethod
    def _find_conflicting_question(
        db: Session, conflicting_key: str, asked_questions: Set[int]
    ) -> Optional[Question]:
        """
        Given a conflicting previous-answer key (attribute_key:target_value),
        find and return the actual Question ORM object that was previously answered.
        """
        attr, value = conflicting_key.split(":", 1)
        questions_for_attr = QuestionRepository.get_by_attribute(db, attr)
        for q in questions_for_attr:
            if str(q.target_value or "") == value and q.id in asked_questions:
                return q
        return None

    @staticmethod
    def _score_question(
        question: Question,
        candidates: List[GameCandidate],
        facts_by_char_attr: Dict,
        questions_asked_count: int,
        max_questions: int,
    ) -> float:
        """
        Compute composite score for a question.
        """
        info_gain = QuestionSelector._calculate_information_gain(question, candidates, facts_by_char_attr)
        coverage = QuestionSelector._calculate_coverage(question, candidates, facts_by_char_attr)

        if coverage == 0.0:
            return 0.0

        reliability = QuestionSelector._calculate_reliability(question, candidates, facts_by_char_attr)
        novelty = 1.0 - (questions_asked_count / max_questions * 0.3)

        score = info_gain * coverage * reliability * novelty * question.weight
        return max(0.0, score)

    @staticmethod
    def _calculate_information_gain(
        question: Question, candidates: List[GameCandidate], facts_by_char_attr: Dict
    ) -> float:
        if not candidates:
            return 0.0

        yes_count = 0
        for cand in candidates:
            fact = facts_by_char_attr.get((cand.character_id, question.attribute_key))
            if fact:
                yes_count += 1

        n = len(candidates)
        p_yes = yes_count / n if n > 0 else 0.5
        p_no = 1 - p_yes

        if p_yes == 0 or p_no == 0:
            return 0.1
        entropy = -(p_yes * math.log2(p_yes) + p_no * math.log2(p_no))
        return min(entropy, 1.0)

    @staticmethod
    def _calculate_coverage(
        question: Question, candidates: List[GameCandidate], facts_by_char_attr: Dict
    ) -> float:
        if not candidates:
            return 0.0

        covered = 0
        for cand in candidates:
            fact = facts_by_char_attr.get((cand.character_id, question.attribute_key))
            if fact:
                covered += 1

        return covered / len(candidates)

    @staticmethod
    def _calculate_reliability(
        question: Question, candidates: List[GameCandidate], facts_by_char_attr: Dict
    ) -> float:
        confidences = []
        for cand in candidates:
            fact = facts_by_char_attr.get((cand.character_id, question.attribute_key))
            if fact:
                confidences.append(fact.confidence)

        if not confidences:
            return 0.5

        return sum(confidences) / len(confidences)

    @staticmethod
    def _get_previous_answers(db: Session, game_id: int) -> Dict[str, str]:
        """Get the most recent answer for each question, keyed by attribute_key:target_value."""
        answers = GameAnswerRepository.get_by_game(db, game_id)
        previous_answers = {}
        for ans in answers:
            question = QuestionRepository.get_by_id(db, ans.question_id)
            if question:
                key = f"{question.attribute_key}:{question.target_value or ''}"
                previous_answers[key] = ans.answer
        return previous_answers

    @staticmethod
    def _get_asked_questions(db: Session, game_id: int) -> Set[int]:
        """Get set of question IDs already asked in this game (each asked at most once)."""
        answers = GameAnswerRepository.get_by_game(db, game_id)
        return {answer.question_id for answer in answers}

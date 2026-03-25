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
    """

    @staticmethod
    def select_next_question(
        db: Session, game_id: int, max_questions: int = 20
    ) -> Question:
        """Select the next best question for the game."""
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        if not candidates:
            return None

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
            if QuestionSelector._is_conflicting_question(q, previous_answers):
                # Instead of skipping, return a reconsideration question
                conflicting_q = QuestionSelector._find_conflicting_question(q, previous_answers)
                if conflicting_q:
                    return conflicting_q
                continue

            score = QuestionSelector._score_question(
                q, candidates, facts_by_char_attr, len(asked_questions), max_questions
            )
            scored_questions.append((q, score))

        # Return highest-scored question
        if scored_questions:
            scored_questions.sort(key=lambda x: x[1], reverse=True)
            return scored_questions[0][0]

        # Fallback: return any unanswered question (but not the last asked one)
        unanswered = [q for q in all_questions if q.id not in asked_questions]
        if unanswered:
            # Sort by ID to ensure deterministic ordering
            unanswered.sort(key=lambda q: q.id)
            return unanswered[0]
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
        # Information gain: how well does it split candidates?
        info_gain = QuestionSelector._calculate_information_gain(question, candidates, facts_by_char_attr)

        # Coverage: what fraction of candidates have this fact?
        coverage = QuestionSelector._calculate_coverage(question, candidates, facts_by_char_attr)
        
        # Skip questions with no coverage (no characters have this attribute)
        if coverage == 0.0:
            return 0.0

        # Reliability: average confidence of facts
        reliability = QuestionSelector._calculate_reliability(question, candidates, facts_by_char_attr)

        # Novelty penalty: penalize if we've asked similar questions
        novelty = 1.0 - (questions_asked_count / max_questions * 0.3)

        score = info_gain * coverage * reliability * novelty * question.weight
        return max(0.0, score)

    @staticmethod
    def _calculate_information_gain(
        question: Question, candidates: List[GameCandidate], facts_by_char_attr: Dict
    ) -> float:
        """
        Information gain: measure how evenly a question splits candidates.
        Perfect split = 1.0
        """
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

        # Entropy: 0 for pure split, 1 for even split
        if p_yes == 0 or p_no == 0:
            return 0.1
        entropy = -(p_yes * math.log2(p_yes) + p_no * math.log2(p_no))

        # Return entropy-based gain (max 1.0)
        return min(entropy, 1.0)

    @staticmethod
    def _calculate_coverage(
        question: Question, candidates: List[GameCandidate], facts_by_char_attr: Dict
    ) -> float:
        """
        Coverage: fraction of candidates that have this attribute.
        """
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
        """
        Reliability: average confidence score of relevant facts.
        """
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
        """Get previous answers by attribute key."""
        answers = GameAnswerRepository.get_by_game(db, game_id)
        previous_answers = {}
        for ans in answers:
            question = QuestionRepository.get_by_id(db, ans.question_id)
            if question:
                key = f"{question.attribute_key}:{question.target_value}"
                previous_answers[key] = ans.answer
        return previous_answers

    @staticmethod
    def _get_asked_questions(db: Session, game_id: int) -> Set[int]:
        """Get set of question IDs already asked in this game."""
        from app.repositories import GameAnswerRepository
        answers = GameAnswerRepository.get_by_game(db, game_id)
        return {answer.question_id for answer in answers}

    @staticmethod
    def _find_conflicting_question(question: Question, previous_answers: Dict[str, str]) -> Optional[Question]:
        """
        Find if this question conflicts with previous answers.
        Instead of just detecting conflict, return the question that would conflict
        so the user can reconsider their answer.
        For example, if user said YES to "male", and we want to ask "female",
        return the "male" question so they can change their answer.
        """
        current_key = f"{question.attribute_key}:{question.target_value or ''}"

        # Check for direct conflicts on the same attribute
        for prev_key, prev_answer in previous_answers.items():
            prev_attr, prev_value = prev_key.split(":", 1)

            # Same attribute, different values
            if (question.attribute_key == prev_attr and
                question.target_value != prev_value and
                prev_answer == "yes"):
                # User said YES to one value, so asking about another value is redundant
                # Return a question about the previous answer to let them reconsider
                from app.models.database import Question
                # Create a synthetic question for the conflicting attribute
                # This will prompt the user to reconsider their previous answer
                reconsideration_text = f"I think you may have answered incorrectly earlier. You said YES to '{prev_value}' for {prev_attr}. Would you like to reconsider that answer?"
                return Question(
                    id=-1,  # Special ID to indicate this is a reconsideration question
                    attribute_key=prev_attr,
                    operator="is",
                    target_value=prev_value,
                    text=reconsideration_text,
                    weight=1.0,
                    enabled=True,
                    is_reconsideration=True,
                    original_question_id=None  # We'll set this later if needed
                )

        return None

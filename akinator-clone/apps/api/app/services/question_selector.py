import math
import random
from typing import List, Dict, Set, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.database import GameCandidate, Question, CharacterFact
from app.repositories import (
    GameCandidateRepository,
    GameAnswerRepository,
    QuestionRepository,
    CharacterFactRepository,
)

FIRST_QUESTION_ATTR = "is_real"
FIRST_QUESTION_TARGET = "True"


class QuestionSelector:
    """
    Decision-tree question selector based on information gain.
    
    Key properties:
    - First question is ALWAYS "Is this a real person?" (is_real = True)
    - Uses entropy-based information gain (ID3 style) to pick best next question
    - Each question is asked at most once
    - Weighted random tie-breaking for variety
    - Handles conflicting answers for mutually exclusive attributes
    """

    # Attributes where values are mutually exclusive per character
    MUTUALLY_EXCLUSIVE_ATTRIBUTES = {
        "gender", "is_real", "is_alive", "is_fictional",
        "is_villain", "is_protagonist", "has_superpower", "has_magic",
        "is_animated", "medium", "era", "region",
    }

    @staticmethod
    def select_next_question(
        db: Session, game_id: int, max_questions: int = 20
    ) -> Tuple[Optional[Question], bool]:
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        if not candidates:
            return None, False

        asked_questions = QuestionSelector._get_asked_questions(db, game_id)
        previous_answers = QuestionSelector._get_previous_answers(db, game_id)

        # ── STEP 1: Force the very first question to be "Is this a real person?" ──
        if not asked_questions:
            first_q = QuestionSelector._find_first_question(db)
            if first_q:
                return first_q, False

        # ── STEP 2: Pre-load all character facts to avoid N+1 queries ──
        candidate_ids = [c.character_id for c in candidates]
        all_facts = db.query(CharacterFact).filter(
            CharacterFact.character_id.in_(candidate_ids)
        ).all()

        facts_by_char_attr = {}
        for fact in all_facts:
            key = (fact.character_id, fact.attribute_key)
            facts_by_char_attr[key] = fact

        # ── STEP 3: Score candidate questions ──
        all_questions = QuestionRepository.get_all_enabled(db)
        scored_questions = []

        for q in all_questions:
            if q.id in asked_questions:
                continue

            # Check for conflicts with previous answers (mutually exclusive attributes)
            conflicting_key = QuestionSelector._is_conflicting_question(q, previous_answers)
            if conflicting_key:
                prev_q = QuestionSelector._find_conflicting_question(db, conflicting_key, asked_questions)
                if prev_q:
                    return prev_q, True
                continue

            # Skip questions with zero coverage (irrelevant to any candidate)
            coverage = QuestionSelector._calculate_coverage(q, candidates, facts_by_char_attr)
            if coverage == 0.0:
                continue

            score = QuestionSelector._score_question(
                q, candidates, facts_by_char_attr, len(asked_questions), max_questions
            )
            if score > 0:
                scored_questions.append((q, score))

        if not scored_questions:
            # Fallback: any unanswered question
            unanswered = [q for q in all_questions if q.id not in asked_questions]
            if unanswered:
                return random.choice(unanswered), False
            return None, False

        # ── STEP 4: Weighted random selection among top-N questions ──
        # This prevents always asking the same next question for identical game states
        scored_questions.sort(key=lambda x: x[1], reverse=True)
        top_n = max(1, min(5, len(scored_questions)))
        top_questions = scored_questions[:top_n]

        # Weighted random: higher score = higher probability
        questions = [item[0] for item in top_questions]
        weights = [item[1] ** 2 for item in top_questions]  # square to emphasize top
        total_weight = sum(weights)
        norm_weights = [w / total_weight for w in weights]
        selected = random.choices(questions, weights=norm_weights, k=1)[0]

        return selected, False

    @staticmethod
    def _find_first_question(db: Session) -> Optional[Question]:
        """Find the forced first question: is_real = True."""
        questions = QuestionRepository.get_by_attribute(db, FIRST_QUESTION_ATTR)
        for q in questions:
            if str(q.target_value or "").lower() in ("true", "1"):
                return q
        # Fallback: any is_real question
        if questions:
            return questions[0]
        return None

    @staticmethod
    def _is_conflicting_question(
        question: Question, previous_answers: Dict[str, str]
    ) -> Optional[str]:
        """
        Detect conflicts for mutually exclusive attributes.
        Returns the key of the conflicting answer, or None.
        """
        if question.attribute_key not in QuestionSelector.MUTUALLY_EXCLUSIVE_ATTRIBUTES:
            return None
        for prev_key, prev_answer in previous_answers.items():
            if ":" not in prev_key:
                continue
            prev_attr, prev_value = prev_key.split(":", 1)
            if (
                question.attribute_key == prev_attr
                and str(question.target_value or "") != prev_value
                and prev_answer in ("yes", "probably")
            ):
                return prev_key
        return None

    @staticmethod
    def _find_conflicting_question(
        db: Session, conflicting_key: str, asked_questions: Set[int]
    ) -> Optional[Question]:
        """Return the Question object that was previously answered and now conflicts."""
        if ":" not in conflicting_key:
            return None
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
        Decision-tree score = information_gain × reliability × base_weight.
        Higher info gain = better split of remaining candidates.
        """
        info_gain = QuestionSelector._calculate_information_gain(
            question, candidates, facts_by_char_attr
        )
        reliability = QuestionSelector._calculate_reliability(
            question, candidates, facts_by_char_attr
        )

        # Slight decay over time so harder questions are asked later
        novelty = max(0.5, 1.0 - (questions_asked_count / max_questions) * 0.2)

        score = info_gain * reliability * novelty * question.weight
        return max(0.0, score)

    @staticmethod
    def _calculate_information_gain(
        question: Question,
        candidates: List[GameCandidate],
        facts_by_char_attr: Dict,
    ) -> float:
        """
        Entropy-based information gain (ID3).
        
        For each candidate, determine if answering YES would be correct for them.
        The question that evenly splits candidates YES/NO has highest gain (entropy = 1.0).
        """
        if not candidates:
            return 0.0

        n = len(candidates)
        yes_count = 0

        for cand in candidates:
            fact = facts_by_char_attr.get((cand.character_id, question.attribute_key))
            if fact and QuestionSelector._fact_matches_question(fact, question):
                yes_count += 1

        p_yes = yes_count / n
        p_no = 1.0 - p_yes

        # Perfect split = entropy 1.0; all same = entropy 0.0
        if p_yes == 0.0 or p_no == 0.0:
            return 0.05  # small non-zero so it's still considered
        entropy = -(p_yes * math.log2(p_yes) + p_no * math.log2(p_no))
        return min(entropy, 1.0)

    @staticmethod
    def _fact_matches_question(fact: CharacterFact, question: Question) -> bool:
        """Check if a character's fact would give a YES answer to this question."""
        value_data = fact.value_json
        if not isinstance(value_data, dict):
            return False
        fact_value = value_data.get("value")
        target = question.target_value

        if question.operator in ("is", "has"):
            # Compare string representations
            return str(fact_value).lower() == str(target).lower()
        elif question.operator == "before":
            try:
                return float(fact_value) < float(target)
            except (ValueError, TypeError):
                return False
        elif question.operator == "after":
            try:
                return float(fact_value) > float(target)
            except (ValueError, TypeError):
                return False
        return False

    @staticmethod
    def _calculate_coverage(
        question: Question,
        candidates: List[GameCandidate],
        facts_by_char_attr: Dict,
    ) -> float:
        """Fraction of candidates that have this attribute at all."""
        if not candidates:
            return 0.0
        covered = sum(
            1 for c in candidates
            if (c.character_id, question.attribute_key) in facts_by_char_attr
        )
        return covered / len(candidates)

    @staticmethod
    def _calculate_reliability(
        question: Question,
        candidates: List[GameCandidate],
        facts_by_char_attr: Dict,
    ) -> float:
        """Average confidence of matching facts across candidates."""
        confidences = [
            facts_by_char_attr[(c.character_id, question.attribute_key)].confidence
            for c in candidates
            if (c.character_id, question.attribute_key) in facts_by_char_attr
        ]
        return sum(confidences) / len(confidences) if confidences else 0.5

    @staticmethod
    def _get_previous_answers(db: Session, game_id: int) -> Dict[str, str]:
        """Map of attribute_key:target_value → answer."""
        answers = GameAnswerRepository.get_by_game(db, game_id)
        result = {}
        for ans in answers:
            question = QuestionRepository.get_by_id(db, ans.question_id)
            if question:
                key = f"{question.attribute_key}:{question.target_value or ''}"
                result[key] = ans.answer
        return result

    @staticmethod
    def _get_asked_questions(db: Session, game_id: int) -> Set[int]:
        """Set of question IDs already answered in this game."""
        answers = GameAnswerRepository.get_by_game(db, game_id)
        return {a.question_id for a in answers}

from pydantic import BaseModel
from typing import Optional, List
from enum import Enum
from datetime import datetime


class AnswerType(str, Enum):
    YES = "yes"
    NO = "no"
    PROBABLY = "probably"
    PROBABLY_NOT = "probably_not"
    UNKNOWN = "unknown"


# Character schemas
class CharacterBase(BaseModel):
    name: str
    entity_type: str
    domain: str
    description: Optional[str] = None
    wikidata_id: Optional[str] = None
    wikipedia_title: Optional[str] = None


class CharacterCreate(CharacterBase):
    external_id: str
    slug: str


class CharacterResponse(CharacterBase):
    id: int
    external_id: str
    slug: str
    popularity_score: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Question schemas
class QuestionResponse(BaseModel):
    id: int
    attribute_key: str
    operator: str
    target_value: Optional[str]
    text_vi: str
    text_en: str
    weight: float
    enabled: bool
    is_reconsideration: bool = False

    class Config:
        from_attributes = True


# Game schemas
class GameStartRequest(BaseModel):
    user_id: Optional[str] = None


class GameStartResponse(BaseModel):
    game_id: str
    session_id: str
    first_question: QuestionResponse
    total_questions_available: int


class GameAnswerRequest(BaseModel):
    game_id: str
    question_id: int
    answer: AnswerType


class GameCandidate(BaseModel):
    id: int
    name: str
    score: float
    eliminated: bool


class GameAnswerResponse(BaseModel):
    question_count: int
    next_question: Optional[QuestionResponse]
    top_candidates: List[GameCandidate]
    ready_to_guess: bool
    total_candidates: int
    is_reconsideration: bool = False


class GuessResponse(BaseModel):
    character_id: int
    character_name: str
    confidence: float


class GuessFeedbackRequest(BaseModel):
    game_id: str
    correct: bool
    correct_character_id: Optional[int] = None


class TeachMeRequest(BaseModel):
    game_id: str
    character_name: str
    character_type: str
    character_domain: str


class TeachMeResponse(BaseModel):
    character_id: int
    message: str

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    GameStartRequest,
    GameStartResponse,
    GameAnswerRequest,
    GameAnswerResponse,
    GuessResponse,
    GuessFeedbackRequest,
    AnswerType,
    QuestionResponse,
    GameCandidate as GameCandidateSchema,
)
from app.services.game import GameService
from app.repositories import (
    GameRepository,
    GameCandidateRepository,
    QuestionRepository,
    CharacterRepository,
)

router = APIRouter()


@router.post("/start", response_model=GameStartResponse)
async def start_game(request: GameStartRequest, db: Session = Depends(get_db)):
    """Start a new game."""
    game_id, session_id = GameService.start_game(db, request.user_id)

    question, _ = GameService.get_next_question(db, game_id)
    if not question:
        raise HTTPException(status_code=500, detail="No questions available")

    return GameStartResponse(
        game_id=str(game_id),
        session_id=session_id,
        first_question=QuestionResponse.from_orm(question),
        total_questions_available=len(QuestionRepository.get_all_enabled(db)),
    )


@router.post("/answer", response_model=GameAnswerResponse)
async def answer_question(request: GameAnswerRequest, db: Session = Depends(get_db)):
    """Answer a question and get the next one."""
    game_id = int(request.game_id)

    game = GameRepository.get_by_id(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    next_question, is_reconsideration, active_count, ready_to_guess = GameService.answer_question(
        db, game_id, request.question_id, request.answer
    )

    top_candidates_data = GameService.get_top_candidates(db, game_id)
    top_candidates = [
        GameCandidateSchema(
            id=char.id, name=char.name, score=score, eliminated=False
        )
        for char, score in top_candidates_data
    ]

    next_q_response = None
    if next_question:
        q_resp = QuestionResponse.from_orm(next_question)
        q_resp.is_reconsideration = is_reconsideration
        next_q_response = q_resp

    return GameAnswerResponse(
        question_count=game.question_count,
        next_question=next_q_response,
        top_candidates=top_candidates,
        ready_to_guess=ready_to_guess,
        total_candidates=active_count,
        is_reconsideration=is_reconsideration,
    )


@router.post("/guess", response_model=GuessResponse)
async def make_guess(game_id: str, db: Session = Depends(get_db)):
    """Make a guess for the character."""
    game_id_int = int(game_id)
    game = GameRepository.get_by_id(db, game_id_int)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    char = GameService.make_guess(db, game_id_int)
    if not char:
        raise HTTPException(status_code=500, detail="No candidates to guess")

    candidates = GameCandidateRepository.get_active_by_game(db, game_id_int)
    confidence = 0.5
    if candidates:
        top_score = candidates[0].score
        runner_up_score = candidates[1].score if len(candidates) > 1 else 0.0
        if top_score > 0:
            confidence = top_score / (top_score + runner_up_score + 0.001)

    return GuessResponse(
        character_id=char.id,
        character_name=char.name,
        confidence=min(0.99, confidence),
    )


@router.post("/guess-feedback")
async def guess_feedback(request: GuessFeedbackRequest, db: Session = Depends(get_db)):
    """Record feedback on the guess."""
    game_id = int(request.game_id)
    game = GameRepository.get_by_id(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    GameService.record_guess_feedback(
        db, game_id, request.correct, request.correct_character_id
    )

    return {"success": True, "message": "Feedback recorded"}

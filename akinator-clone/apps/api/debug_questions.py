#!/usr/bin/env python3
"""
Debug script for question selection.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.services.game import GameService

def debug_game_start():
    db = SessionLocal()
    try:
        print("=== DEBUG GAME START ===")

        # Check characters first
        from app.repositories import CharacterRepository
        all_characters = CharacterRepository.get_all_active(db)
        print(f"Total active characters: {len(all_characters)}")

        # Start a new game
        print("Starting game...")
        game_id, session_id = GameService.start_game(db, "test_user")
        print(f"Created game: {game_id}, session: {session_id}")

        # Check candidates
        from app.repositories import GameCandidateRepository
        candidates = GameCandidateRepository.get_active_by_game(db, game_id)
        print(f"Active candidates: {len(candidates)}")

        # Get next question
        print("Getting next question...")
        question = GameService.get_next_question(db, game_id)
        print(f"Next question: {question}")

        if question:
            print(f"Question text: {question.text_en}")
        else:
            print("No question returned!")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    debug_game_start()
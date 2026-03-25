from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.models.database import Character, CharacterFact, Question, Game, GameAnswer, GameCandidate, Alias
from app.schemas import CharacterCreate
from typing import List, Optional


class CharacterRepository:
    @staticmethod
    def create(db: Session, char: CharacterCreate) -> Character:
        db_char = Character(**char.dict())
        db.add(db_char)
        db.commit()
        db.refresh(db_char)
        return db_char

    @staticmethod
    def get_by_id(db: Session, char_id: int) -> Optional[Character]:
        return db.query(Character).filter(Character.id == char_id).first()

    @staticmethod
    def get_by_wikidata_id(db: Session, wikidata_id: str) -> Optional[Character]:
        return db.query(Character).filter(Character.wikidata_id == wikidata_id).first()

    @staticmethod
    def get_by_slug(db: Session, slug: str) -> Optional[Character]:
        return db.query(Character).filter(Character.slug == slug).first()

    @staticmethod
    def get_all_active(db: Session, skip: int = 0, limit: int = 100) -> List[Character]:
        return db.query(Character).filter(Character.is_active == True).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_domain(db: Session, domain: str, active_only: bool = True) -> List[Character]:
        query = db.query(Character).filter(Character.domain == domain)
        if active_only:
            query = query.filter(Character.is_active == True)
        return query.all()

    @staticmethod
    def update_popularity(db: Session, char_id: int, score: float):
        char = db.query(Character).filter(Character.id == char_id).first()
        if char:
            char.popularity_score = score
            db.commit()


class CharacterFactRepository:
    @staticmethod
    def create(db: Session, char_id: int, attribute_key: str, value_json: dict, 
               source: str, confidence: float = 1.0, source_ref: Optional[str] = None) -> CharacterFact:
        fact = CharacterFact(
            character_id=char_id,
            attribute_key=attribute_key,
            value_json=value_json,
            source=source,
            source_ref=source_ref,
            confidence=confidence,
        )
        db.add(fact)
        db.commit()
        db.refresh(fact)
        return fact

    @staticmethod
    def get_by_character_and_attribute(db: Session, char_id: int, attribute_key: str) -> Optional[CharacterFact]:
        return db.query(CharacterFact).filter(
            CharacterFact.character_id == char_id,
            CharacterFact.attribute_key == attribute_key
        ).first()

    @staticmethod
    def get_by_character(db: Session, char_id: int) -> List[CharacterFact]:
        return db.query(CharacterFact).filter(CharacterFact.character_id == char_id).all()


class QuestionRepository:
    @staticmethod
    def create(db: Session, attribute_key: str, operator: str, text_vi: str, text_en: str,
               target_value: Optional[str] = None, weight: float = 1.0) -> Question:
        q = Question(
            attribute_key=attribute_key,
            operator=operator,
            target_value=target_value,
            text_vi=text_vi,
            text_en=text_en,
            weight=weight,
        )
        db.add(q)
        db.commit()
        db.refresh(q)
        return q

    @staticmethod
    def get_by_id(db: Session, q_id: int) -> Optional[Question]:
        return db.query(Question).filter(Question.id == q_id).first()

    @staticmethod
    def get_all_enabled(db: Session) -> List[Question]:
        return db.query(Question).filter(Question.enabled == True).all()

    @staticmethod
    def get_by_attribute(db: Session, attribute_key: str) -> List[Question]:
        return db.query(Question).filter(
            Question.attribute_key == attribute_key,
            Question.enabled == True
        ).all()


class GameRepository:
    @staticmethod
    def create(db: Session, session_id: str) -> Game:
        game = Game(session_id=session_id)
        db.add(game)
        db.commit()
        db.refresh(game)
        return game

    @staticmethod
    def get_by_session_id(db: Session, session_id: str) -> Optional[Game]:
        return db.query(Game).filter(Game.session_id == session_id).first()

    @staticmethod
    def get_by_id(db: Session, game_id: int) -> Optional[Game]:
        return db.query(Game).filter(Game.id == game_id).first()

    @staticmethod
    def update_guess(db: Session, game_id: int, character_id: int):
        game = db.query(Game).filter(Game.id == game_id).first()
        if game:
            game.final_guess_id = character_id
            db.commit()


class GameAnswerRepository:
    @staticmethod
    def create(db: Session, game_id: int, question_id: int, answer: str,
               candidate_count_before: int, candidate_count_after: int) -> GameAnswer:
        ga = GameAnswer(
            game_id=game_id,
            question_id=question_id,
            answer=answer,
            candidate_count_before=candidate_count_before,
            candidate_count_after=candidate_count_after,
        )
        db.add(ga)
        db.commit()
        db.refresh(ga)
        return ga

    @staticmethod
    def get_by_game(db: Session, game_id: int) -> List[GameAnswer]:
        return db.query(GameAnswer).filter(GameAnswer.game_id == game_id).order_by(GameAnswer.created_at).all()


class GameCandidateRepository:
    @staticmethod
    def create(db: Session, game_id: int, character_id: int, score: float = 0.0) -> GameCandidate:
        gc = GameCandidate(game_id=game_id, character_id=character_id, score=score)
        db.add(gc)
        db.commit()
        db.refresh(gc)
        return gc

    @staticmethod
    def get_by_game(db: Session, game_id: int) -> List[GameCandidate]:
        return db.query(GameCandidate).filter(GameCandidate.game_id == game_id).order_by(desc(GameCandidate.score)).all()

    @staticmethod
    def get_active_by_game(db: Session, game_id: int) -> List[GameCandidate]:
        return db.query(GameCandidate).filter(
            GameCandidate.game_id == game_id,
            GameCandidate.eliminated == False
        ).order_by(desc(GameCandidate.score)).all()

    @staticmethod
    def update_score(db: Session, candidate_id: int, new_score: float):
        cand = db.query(GameCandidate).filter(GameCandidate.id == candidate_id).first()
        if cand:
            cand.score = new_score
            db.commit()

    @staticmethod
    def eliminate(db: Session, candidate_id: int):
        cand = db.query(GameCandidate).filter(GameCandidate.id == candidate_id).first()
        if cand:
            cand.eliminated = True
            db.commit()


class AliasRepository:
    @staticmethod
    def create(db: Session, character_id: int, alias: str, language: str = "en") -> Alias:
        a = Alias(character_id=character_id, alias=alias, language=language)
        db.add(a)
        db.commit()
        db.refresh(a)
        return a

    @staticmethod
    def get_by_character(db: Session, character_id: int) -> List[Alias]:
        return db.query(Alias).filter(Alias.character_id == character_id).all()

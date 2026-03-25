from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, ForeignKey, JSON, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class EntityType(str, enum.Enum):
    PERSON = "person"
    FICTIONAL_CHARACTER = "fictional_character"
    WORK = "work"
    TEAM = "team"
    ORGANIZATION = "organization"


class Domain(str, enum.Enum):
    REAL = "real"
    FICTION = "fiction"
    MIXED = "mixed"


class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False, index=True)
    slug = Column(String, unique=True, nullable=False, index=True)
    entity_type = Column(SQLEnum(EntityType), nullable=False)
    domain = Column(SQLEnum(Domain), nullable=False)
    description = Column(Text, nullable=True)
    wikidata_id = Column(String, nullable=True, unique=True)
    wikipedia_title = Column(String, nullable=True)
    popularity_score = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aliases = relationship("Alias", back_populates="character", cascade="all, delete-orphan")
    facts = relationship("CharacterFact", back_populates="character", cascade="all, delete-orphan")
    game_candidates = relationship("GameCandidate", back_populates="character", cascade="all, delete-orphan")


class Alias(Base):
    __tablename__ = "aliases"

    id = Column(Integer, primary_key=True, index=True)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    alias = Column(String, nullable=False, index=True)
    language = Column(String, default="en")
    created_at = Column(DateTime, default=datetime.utcnow)

    character = relationship("Character", back_populates="aliases")


class CharacterFact(Base):
    __tablename__ = "character_facts"

    id = Column(Integer, primary_key=True, index=True)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    attribute_key = Column(String, nullable=False, index=True)
    value_json = Column(JSON, nullable=False)
    confidence = Column(Float, default=1.0)
    source = Column(String, nullable=False)
    source_ref = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    character = relationship("Character", back_populates="facts")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    attribute_key = Column(String, nullable=False, index=True)
    operator = Column(String, nullable=False)
    target_value = Column(String, nullable=True)
    text_vi = Column(String, nullable=False)
    text_en = Column(String, nullable=False)
    weight = Column(Float, default=1.0)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, nullable=False, index=True)
    final_guess_id = Column(Integer, ForeignKey("characters.id"), nullable=True)
    guess_correct = Column(Boolean, nullable=True)
    question_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    answers = relationship("GameAnswer", back_populates="game", cascade="all, delete-orphan")
    candidates = relationship("GameCandidate", back_populates="game", cascade="all, delete-orphan")


class GameAnswer(Base):
    __tablename__ = "game_answers"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    answer = Column(String, nullable=False)
    candidate_count_before = Column(Integer, nullable=False)
    candidate_count_after = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    game = relationship("Game", back_populates="answers")


class GameCandidate(Base):
    __tablename__ = "game_candidates"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False)
    score = Column(Float, default=0.0)
    eliminated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    game = relationship("Game", back_populates="candidates")
    character = relationship("Character", back_populates="game_candidates")

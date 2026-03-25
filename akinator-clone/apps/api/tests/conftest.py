import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.database import *

# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


@pytest.fixture
def db():
    db = TestingSessionLocal()
    yield db
    db.close()


@pytest.fixture
def test_character(db):
    """Create a test character."""
    from app.repositories import CharacterRepository
    from app.schemas import CharacterCreate

    char = CharacterRepository.create(
        db,
        CharacterCreate(
            name="Test Person",
            entity_type="person",
            domain="real",
            external_id="test_001",
            slug="test-person",
        ),
    )
    return char


@pytest.fixture
def test_game(db, test_character):
    """Create a test game with candidates."""
    from app.repositories import GameRepository, GameCandidateRepository

    game = GameRepository.create(db, "test_session_123")
    GameCandidateRepository.create(db, game.id, test_character.id, score=0.5)
    return game

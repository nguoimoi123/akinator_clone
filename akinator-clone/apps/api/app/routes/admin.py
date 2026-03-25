from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import CharacterCreate, CharacterResponse
from app.repositories import CharacterRepository

router = APIRouter()


@router.post("/character", response_model=CharacterResponse)
async def create_character(char: CharacterCreate, db: Session = Depends(get_db)):
    """Create a new character (admin endpoint)."""
    existing = CharacterRepository.get_by_slug(db, char.slug)
    if existing:
        raise HTTPException(status_code=400, detail="Character slug already exists")

    char_obj = CharacterRepository.create(db, char)
    return CharacterResponse.from_orm(char_obj)


@router.get("/character/{char_id}", response_model=CharacterResponse)
async def get_character(char_id: int, db: Session = Depends(get_db)):
    """Get a character by ID."""
    char = CharacterRepository.get_by_id(db, char_id)
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")
    return CharacterResponse.from_orm(char)


@router.post("/reingest")
async def reingest_wikidata(db: Session = Depends(get_db)):
    """Trigger Wikidata ingestion (placeholder)."""
    return {"message": "Ingestion started"}

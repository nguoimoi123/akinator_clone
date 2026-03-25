"""
Seed data initialization script.
"""

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.database import *
from app.jobs.wikidata_ingestion import WikidataIngestionService


def seed_database():
    """Initialize database with seed data."""
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        print("Seeding database...")

        # Ingest characters
        WikidataIngestionService.ingest_characters(db, limit=200)

        # Generate questions
        WikidataIngestionService.generate_questions(db)

        print("Database seeded successfully!")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

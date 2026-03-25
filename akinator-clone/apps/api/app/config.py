import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///d:/Python/chatbotai/bot/bot2/akinator-clone/apps/api/akinator.db"
    )

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # API
    API_TITLE: str = "Akinator Clone API"
    API_VERSION: str = "0.1.0"

    # Game settings
    DEFAULT_CANDIDATES_LIMIT: int = 50
    GUESS_CONFIDENCE_THRESHOLD: float = 0.7
    MAX_QUESTIONS_BEFORE_GUESS: int = 20
    TOP_CANDIDATES_TO_SHOW: int = 5


settings = Settings()

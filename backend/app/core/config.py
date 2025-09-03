# This module defines the Settings class for FastAPI configuration.
# It loads environment variables from a .env file using Pydantic BaseSettings.
import os
from dotenv import load_dotenv

load_dotenv()
class Settings:
    # Database URL with validation
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 15))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))
    

settings = Settings()


# Usage example:
# from app.core.config import settings
# db_url = settings.DATABASE_URL 
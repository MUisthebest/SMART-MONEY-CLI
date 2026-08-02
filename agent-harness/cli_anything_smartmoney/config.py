import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# Configuration
BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
# smartMoney_AI — separate FastAPI microservice (OCR/ASR extraction + text classification).
AI_BASE_URL = os.getenv("AI_BASE_URL", "http://localhost:8000")

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

__all__ = ["BASE_URL", "AI_BASE_URL", "DEBUG"]

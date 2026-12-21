"""Settings, read from environment variables or backend/.env."""

import os
from pathlib import Path
from urllib.parse import quote, unquote

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        return f"sqlite:///{(BACKEND_DIR / 'voice.db').as_posix()}"
    # Supabase gives postgres:// or postgresql://. SQLAlchemy needs the driver name too.
    _, _, address = url.partition("://")
    login, _, host = address.rpartition("@")
    user, _, password = login.partition(":")
    # Encode symbols such as @ so they don't break the URL.
    password = quote(unquote(password), safe="")
    return f"postgresql+psycopg://{user}:{password}@{host}"


GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "whisper-large-v3-turbo")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
DATABASE_URL = get_database_url()
CORS_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

MAX_AUDIO_BYTES = 10 * 1024 * 1024
HISTORY_LIMIT = 10  # Earlier messages sent to the LLM as context.

"""Environment-backed runtime configuration."""
from pydantic import BaseModel
import os

class Settings(BaseModel):
    app_name: str = "Lolopolo AI"
    version: str = "0.2.0"
    ollama_base_url: str = os.getenv("LOLOPOLO_OLLAMA_URL", "http://127.0.0.1:11434")
    ollama_model: str = os.getenv("LOLOPOLO_MODEL", "qwen2.5:3b")
    request_timeout_seconds: float = float(os.getenv("LOLOPOLO_TIMEOUT", "90"))
    database_path: str = os.getenv("LOLOPOLO_DB", "data/lolopolo.sqlite3")
    max_debate_agents: int = int(os.getenv("LOLOPOLO_MAX_DEBATE_AGENTS", "3"))
    allowed_origins: list[str] = [x.strip() for x in os.getenv("LOLOPOLO_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:5500,https://ammaribrahimbinumar.github.io").split(",") if x.strip()]

settings = Settings()

import os
from pathlib import Path
from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

DATA_DIR = Path(os.getenv("PRORAG_DATA_DIR", str(PROJECT_ROOT / "data")))
DOCUMENTS_DIR = DATA_DIR / "documents"
VECTORSTORE_DIR = DATA_DIR / "vectorstore"

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseModel):
    chunk_size: int = int(os.getenv("PRORAG_CHUNK_SIZE", "800"))
    chunk_overlap: int = int(os.getenv("PRORAG_CHUNK_OVERLAP", "150"))
    top_k: int = int(os.getenv("PRORAG_TOP_K", "3"))
    similarity_threshold: float = float(os.getenv("PRORAG_SIMILARITY_THRESHOLD", "0.05"))
    hybrid_search: bool = os.getenv("PRORAG_HYBRID_SEARCH", "true").lower() == "true"
    llm_provider: str = os.getenv("PRORAG_LLM_PROVIDER", "auto")
    model_name: str = os.getenv("PRORAG_MODEL_NAME", "auto")
    api_key: str = os.getenv("PRORAG_API_KEY", "")
    custom_base_url: str = os.getenv("PRORAG_CUSTOM_BASE_URL", "http://localhost:20128/v1")
    temperature: float = float(os.getenv("PRORAG_TEMPERATURE", "0.2"))


# Global settings instance
active_settings = Settings()

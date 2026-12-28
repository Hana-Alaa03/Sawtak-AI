import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
AUDIO_DIR = DATA_DIR / "audio"
DATABASE_PATH = PROJECT_ROOT / "sawtak.db"

# ASR (Kaggle Jais-ASR API)
SAWTAK_ASR_URL = os.getenv("SAWTAK_ASR_URL", "").strip()
SAWTAK_API_KEY = os.getenv("SAWTAK_API_KEY", "").strip()

# Summarization (Gemini)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip()
GEMINI_FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite").strip()

# Hybrid RAG (Colab API)
RAG_API_URL = os.getenv("RAG_API_URL", "").strip().rstrip("/")
RAG_API_KEY = os.getenv("RAG_API_KEY", "").strip()
RAG_TOP_K = 4

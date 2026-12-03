import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# --- Secrets / Groq settings (read from .env) ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "").strip()
# Reasoning models spend tokens "thinking", so leave plenty of room for the answer
GROQ_MAX_TOKENS = 2000

# --- Embeddings and vector DB ---
CHROMA_DIR = str(BASE_DIR / "chroma_db")
COLLECTION_NAME = "documind_chunks"

# --- Chunking (measured in words, because it is simple and predictable) ---
# 1 word is roughly 1.3 tokens, so 380 words is about 500 tokens
# and 40 words is about 50 tokens.
CHUNK_WORDS = 380
CHUNK_OVERLAP_WORDS = 40

# --- Retrieval ---
TOP_K = 3                # how many chunks we send to the LLM
MIN_SIMILARITY = 0.20    # below this the chunks are unrelated, so we skip the LLM

# --- Upload limits ---
MAX_UPLOAD_MB = 20

# --- Frontend addresses allowed to call this API (Vite's default port) ---
FRONTEND_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
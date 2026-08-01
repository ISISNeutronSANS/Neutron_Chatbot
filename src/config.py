# config.py

import os
from dotenv import load_dotenv

# Load local environment variables from .env if present
load_dotenv()

# Automatically configure GOOGLE_APPLICATION_CREDENTIALS if the file exists and is not set
if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS") and os.path.exists("application_default_credentials.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "application_default_credentials.json"

from pathlib import Path

# Resolve project root dynamically relative to this file
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Paths
DOC_PATH = str(PROJECT_ROOT / "source" / "markdown")

EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "ollama").lower()
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

# Vector Store Path isolated by embedding provider to prevent dimension conflict
CHROMA_PATH = str(PROJECT_ROOT / "data" / f"chroma_db_{EMBED_PROVIDER}")
HASH_DB = str(PROJECT_ROOT / "data" / "hash_db.sqlite")
FTS_DB = str(PROJECT_ROOT / "data" / "content_fts.sqlite")

# Models configuration
OLLAMA_LLM_MODEL = "gemma4:cloud"
OLLAMA_EMBED_MODEL = "mxbai-embed-large"

GOOGLE_LLM_MODEL = "gemini-1.5-flash"
GOOGLE_EMBED_MODEL = "text-embedding-004"

# Maintain legacy names as fallbacks for compatibility where necessary
LLM_MODEL = GOOGLE_LLM_MODEL if LLM_PROVIDER == "google" else OLLAMA_LLM_MODEL
EMBED_MODEL = GOOGLE_EMBED_MODEL if EMBED_PROVIDER == "google" else OLLAMA_EMBED_MODEL



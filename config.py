"""
Central configuration: environment variables, logging/warning suppression,
and shared clients used across the app (LLM, timing helper).
"""
import os
import time as _time

_t0 = _time.time()


def checkpoint(label: str):
    """Print elapsed time since app start — useful for diagnosing slow startup."""
    print(f"[timing] {label}: {_time.time() - _t0:.1f}s", flush=True)


import warnings

# Silence noisy third-party warnings (mem0/huggingface FutureWarning,
# psycopg_pool DeprecationWarning, etc.) — must run before those libs are imported.
warnings.filterwarnings("ignore")
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")  # disables PostHog telemetry client noise
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import logging
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("posthog").setLevel(logging.ERROR)

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
DATABASE_URL = os.getenv("DATABASE_URL")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
RUN_MIGRATIONS = os.getenv("RUN_MIGRATIONS", "false").lower() == "true"

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY,
    streaming=True,
)

checkpoint("config.py loaded (core imports: dotenv, langchain_groq)")
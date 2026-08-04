import os
import io
import contextlib
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from mem0 import Memory

load_dotenv()

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    streaming=True,
)
GROQ_API_KEY=os.getenv("GROQ_API_KEY")

mem0_config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "travel_assistant_memory",
            "host": "localhost",
            "port": 6333,
            "embedding_model_dims": 384,  # matches MiniLM-L6-v2
        },
    },
    "embedder": {
        "provider": "fastembed",
        "config": {
            "model": "sentence-transformers/all-MiniLM-L6-v2",
        },
    },
    "llm": {
        "provider": "groq",
        "config": {
            "model": "llama-3.3-70b-versatile",
            "api_key": os.getenv("GROQ_API_KEY"),
        },
    },
}

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    memory = Memory.from_config(mem0_config)


def _quiet(fn, *args, **kwargs):
    """Run a mem0 call with its internal print()/log noise (spaCy notices,
    promotional messages, PostHog init, etc.) suppressed. Some of this goes
    to stderr rather than stdout, so both are redirected."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args, **kwargs)


def add_memory(user_id: str, content: str, metadata: dict | None = None):
    return _quiet(memory.add, content, user_id=user_id, metadata=metadata or {})


def search_memory(user_id: str, query: str, limit: int = 5):
    result = _quiet(memory.search, query=query, filters={"user_id": user_id}, limit=limit)
    return result.get("results", result)  # mem0 versions vary slightly in return shape


def get_all_memories(user_id: str):
    result = _quiet(memory.get_all, filters={"user_id": user_id})
    return result.get("results", result)  # unwrap the same way search_memory does


def delete_memory(memory_id: str):
    """Delete a single memory by its id."""
    return _quiet(memory.delete, memory_id=memory_id)


def delete_all_memories(user_id: str):
    """Delete every memory stored for a given user."""
    return _quiet(memory.delete_all, user_id=user_id)
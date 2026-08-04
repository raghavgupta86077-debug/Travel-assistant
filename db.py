"""PostgreSQL connection pool + LangGraph checkpointer, with startup retry."""
import time

from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver

from config import DATABASE_URL, RUN_MIGRATIONS, checkpoint

checkpoint("db.py imports done (psycopg_pool, langgraph.checkpoint.postgres)")


def create_pool_with_retry(conninfo: str, max_size: int = 20, retries: int = 5, delay: int = 3) -> ConnectionPool:
    """Create a connection pool, retrying on startup since the DB may not be ready yet."""
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            pool = ConnectionPool(
                conninfo=conninfo,
                max_size=max_size,
                kwargs={"autocommit": True, "prepare_threshold": 0},
            )
            pool.wait()  # blocks until at least one connection is ready
            return pool
        except Exception as e:
            last_exc = e
            print(f"[db] connection attempt {attempt}/{retries} failed: {e}")
            time.sleep(delay)
    raise RuntimeError(f"Could not connect to Postgres after {retries} attempts") from last_exc


pool = create_pool_with_retry(DATABASE_URL)
checkpoint("postgres pool connected")

checkpointer = PostgresSaver(pool)

# Only run schema setup when explicitly requested (e.g. once during deploy/migration),
# not on every process start — avoids race conditions with multiple instances booting at once.
if RUN_MIGRATIONS:
    checkpointer.setup()
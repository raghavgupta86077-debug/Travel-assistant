---
name: travel-assistant
description: Working on the travel_assistant project — a LangGraph-based CLI travel planner with mem0 long-term memory, MCP tool integrations (Tavily, AviationStack, custom weather server), and Postgres checkpointing. Use this whenever modifying agents, the graph pipeline, mem0 memory functions, MCP client wiring, or the CLI menu in this codebase.
---

# Travel Assistant

A CLI travel-planning app built on LangGraph, with long-term memory (mem0 + Qdrant),
MCP tool servers for live data (flights, hotels, weather), and Postgres-backed
conversation checkpointing.

## Architecture

```
main.py          # entry point — imports config, then runs cli.run()
config.py        # env vars, warning/logging suppression, shared ChatGroq llm client
state.py         # TravelState TypedDict — shared graph state shape
db.py            # Postgres ConnectionPool + PostgresSaver checkpointer, with retry
graph.py         # builds & compiles the StateGraph (node/edge wiring)
cli.py           # interactive menu loop: plan trip / view / delete history / exit
agents/
  memory_retrieval.py   # pulls relevant mem0 memories before planning
  flight.py               # AviationStack MCP + LLM -> flight guidance
  hotel.py                 # Tavily MCP -> hotel search results
  weather.py                 # custom weather MCP -> current + forecast
  itinerary.py                # LLM -> day-wise itinerary from all prior results
  final.py                      # streams final report, saves trip to mem0
mcp_client.py     # MultiServerMCPClient wrapper (Tavily, AviationStack, weather)
memory_client.py  # mem0 Memory wrapper (add/search/get_all/delete)
```

**Graph flow**: `memory_retrieval_agent → flight_agent → hotel_agent → weather_agent → itinerary_agent → final_agent`

## Local infra (Docker)

Postgres + Qdrant run via `docker-compose.yml`. Both use `restart: unless-stopped`,
so once started they persist across Docker Desktop restarts — no need to re-run
`docker compose up -d` every session, just confirm with `docker ps`.

- Qdrant: `localhost:6333` (mem0's vector store)
- Postgres: per `DATABASE_URL` in `.env` (LangGraph checkpointing)

`RUN_MIGRATIONS=true` in `.env` must be set for the *first* run against a fresh
Postgres volume (runs `checkpointer.setup()`); set back to `false`/remove after.

## Known gotchas (already fixed, but watch for regressions)

1. **mem0's API is inconsistent across methods in this installed version**:
   - `search()` and `get_all()` require `filters={"user_id": ...}`
   - `delete_all()` requires `user_id=...` directly (NOT wrapped in filters)
   - `get_all()`/`search()` return `{"results": [...]}` — always unwrap with `.get("results", result)`
   - Individual memory entries may be plain strings OR dicts with a `"memory"` key
     depending on version — use the `_memory_text()`/`_memory_id()` helpers in `cli.py`,
     never assume dict shape directly.
   - If you hit `TypeError: unexpected keyword argument` or `AttributeError` on a
     mem0 call, check the exact signature mem0 wants for *that specific method* —
     don't assume consistency with sibling methods.

2. **mem0 prints noisy notices via both stdout AND stderr** (spaCy warnings, PostHog
   telemetry, promotional platform messages). `memory_client.py`'s `_quiet()` helper
   redirects both — if new noise appears, check whether it's coming from a call not
   yet wrapped in `_quiet()`.

3. **Startup is slow** (imports + mem0/fastembed model load + Postgres connect).
   `config.checkpoint(label)` timing helper is sprinkled through `config.py`, `db.py`,
   and `graph.py` — use it to diagnose regressions rather than guessing. The CLI runs
   as a session loop (`while True` in `cli.py`) specifically so this cost is paid once
   per session, not once per action.

4. **`flight_agent` originally had a state-key typo** (`"flight_result"` vs the
   `TravelState`'s `"flight_results"`) that silently broke itinerary generation —
   already fixed, but if you add new state keys, double check every agent's return
   dict matches `state.py` exactly.

## mem0 config

`memory_client.py` uses the OSS/self-hosted stack: Qdrant (vector store), fastembed
(embedder — swapped from sentence-transformers/huggingface for faster cold-start
load), Groq (llm for memory extraction). See `mem0_config` dict in that file.


## When making changes

- New agent → add file in `agents/`, wire into `graph.py`'s node/edge list, add any
  new state fields to `state.py`.
- New mem0 operation → add to `memory_client.py`, wrap in `_quiet()`, verify the
  exact kwarg shape mem0 expects for that method (see gotcha #1).
- New MCP tool/server → wire into `mcp_client.py`'s `MultiServerMCPClient` config,
  add an async wrapper function following the existing pattern.
- Always run a syntax check (`python -c "import ast; ast.parse(open('f.py').read())"`)
  after edits before considering a change done.
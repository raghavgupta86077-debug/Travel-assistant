# Travel Assistant

An AI-powered travel planning CLI built on **LangGraph**, with long-term memory
(**mem0** + **Qdrant**), live data via **MCP** tool servers (Tavily, AviationStack,
a custom weather server), and **PostgreSQL**-backed conversation checkpointing.

Given a destination, it pulls flight guidance, hotel options, and weather
forecasts, recalls relevant past trips from memory, and generates a full
day-wise itinerary — streamed live to the terminal.

## Architecture

```mermaid
flowchart TD
    subgraph CLI["cli.py — interactive menu"]
        Start([User starts session]) --> Menu{Choose action}
        Menu -->|1: Plan a trip| Plan[Collect destination]
        Menu -->|2: View history| ViewHist[get_all_memories]
        Menu -->|3: Delete one| DelOne[delete_memory]
        Menu -->|4: Delete all| DelAll[delete_all_memories]
        Menu -->|5: Exit| End([Close pool & exit])
    end

    Plan --> Invoke[app.invoke — run the graph]

    subgraph Graph["graph.py — LangGraph pipeline"]
        direction LR
        M[memory_retrieval_agent] --> F[flight_agent]
        F --> H[hotel_agent]
        H --> W[weather_agent]
        W --> I[itinerary_agent]
        I --> Fin[final_agent]
    end

    Invoke --> M
    Fin --> Output([Streamed itinerary + report])

    subgraph MCP["mcp_client.py — MCP tool servers"]
        Tavily[(Tavily MCP\nhotel search)]
        Aviation[(AviationStack MCP\nflights/airports)]
        Weather[(Custom Weather MCP\ncurrent + forecast)]
    end

    F -.-> Aviation
    H -.-> Tavily
    W -.-> Weather

    subgraph Memory["memory_client.py — mem0"]
        Mem0[(mem0 Memory)]
        Qdrant[(Qdrant\nvector store)]
        FastEmbed[[fastembed\nembeddings]]
        Mem0 --> Qdrant
        Mem0 --> FastEmbed
    end

    M -.-> Mem0
    Fin -.->|add_memory| Mem0
    ViewHist -.-> Mem0
    DelOne -.-> Mem0
    DelAll -.-> Mem0

    subgraph DB["db.py — PostgreSQL"]
        Pool[(ConnectionPool)]
        Checkpointer[[PostgresSaver\nLangGraph checkpoints]]
        Pool --> Checkpointer
    end

    Invoke -.-> Checkpointer

    Groq{{Groq LLM\nllama-3.3-70b-versatile}}
    F -.-> Groq
    I -.-> Groq
    Fin -.-> Groq

    %% ===== High-contrast orange theme: orange fill, white text everywhere =====
    classDef node fill:#E86A00,color:#FFFFFF,stroke:#5A2900,stroke-width:2px,font-weight:bold;
    classDef terminal fill:#B84E00,color:#FFFFFF,stroke:#5A2900,stroke-width:2px,font-weight:bold;

    class Start,End,Output terminal;
    class Menu,Plan,ViewHist,DelOne,DelAll,Invoke,M,F,H,W,I,Fin,Tavily,Aviation,Weather,Mem0,Qdrant,FastEmbed,Pool,Checkpointer,Groq node;

    style CLI fill:#FF8C1A,color:#FFFFFF,stroke:#5A2900,stroke-width:3px,font-weight:bold;
    style Graph fill:#FF8C1A,color:#FFFFFF,stroke:#5A2900,stroke-width:3px,font-weight:bold;
    style MCP fill:#FF8C1A,color:#FFFFFF,stroke:#5A2900,stroke-width:3px,font-weight:bold;
    style Memory fill:#FF8C1A,color:#FFFFFF,stroke:#5A2900,stroke-width:3px,font-weight:bold;
    style DB fill:#FF8C1A,color:#FFFFFF,stroke:#5A2900,stroke-width:3px,font-weight:bold;

    linkStyle default stroke:#B84E00,stroke-width:2px;
```

## Project structure

```
travel_assistant/
├── main.py               # entry point
├── config.py               # env vars, warning/logging suppression, shared LLM client
├── state.py                  # TravelState (LangGraph state shape)
├── db.py                       # Postgres connection pool + checkpointer
├── graph.py                      # builds & compiles the LangGraph pipeline
├── cli.py                          # interactive menu loop
├── mcp_client.py                     # MCP tool server wrapper (Tavily, AviationStack, weather)
├── memory_client.py                    # mem0 long-term memory wrapper
├── custom_weather_mcp.py                 # custom weather MCP server
├── agents/
│   ├── memory_retrieval.py
│   ├── flight.py
│   ├── hotel.py
│   ├── weather.py
│   ├── itinerary.py
│   └── final.py
├── docker-compose.yml            # Postgres + Qdrant services
├── requirements.txt
├── .env                             # API keys & DB connection (not committed)
└── SKILL.md                           # project context for AI coding assistants
```

## Features

- 🧭 **Multi-agent pipeline** — dedicated agents for memory retrieval, flights, hotels, weather, itinerary building, and final report generation
- 🧠 **Long-term memory** — remembers past trips per user via mem0, recalled automatically on future queries
- ✈️ **Live data via MCP** — flight/airport data (AviationStack), hotel search (Tavily), weather (custom MCP server)
- 💾 **Resumable state** — LangGraph checkpoints persisted to PostgreSQL
- 🗂️ **Session-based CLI** — plan trips, view/delete history, all without restarting the process

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/raghavgupta86077-debug/Travel-assistant.git
cd Travel-assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

```
TAVILY_API_KEY=your_key
AVIATION_API_KEY=your_key
WEATHER_API_KEY=your_key
GROQ_API_KEY=your_key
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/travel_assistant
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
RUN_MIGRATIONS=true   # first run only — creates checkpoint tables
```

### 4. Start Postgres + Qdrant

```bash
docker compose up -d
docker ps   # confirm both containers show "Up"
```

### 5. Run

```bash
python main.py
```

On the very first run, set `RUN_MIGRATIONS=false` afterward so the schema
setup doesn't re-run on every launch.

## Usage

Once running, you'll get an interactive menu:

```
Enter your user ID (or name): raghav

Do you want to (1) plan a trip, (2) view history,
(3) delete one memory, (4) delete all your history,
or (5) exit? Enter 1-5:
```

- **Plan a trip** — enter a destination; the graph runs through flight → hotel
  → weather → itinerary → final report, streamed live.
- **View history** — lists all trips previously saved to memory for this user.
- **Delete one / all** — manage stored memories by ID or in bulk.

## Tech stack

| Layer | Tool |
|---|---|
| Agent orchestration | LangGraph |
| LLM | Groq (`llama-3.3-70b-versatile`) |
| Long-term memory | mem0 (OSS stack) |
| Vector store | Qdrant |
| Embeddings | fastembed (MiniLM-L6-v2) |
| Tool integration | MCP (Model Context Protocol) |
| Conversation persistence | PostgreSQL |
| Containerization | Docker Compose |

## Notes for contributors / AI coding assistants

See [`SKILL.md`](./SKILL.md) for architecture details, known mem0 API
quirks in this codebase, and conventions to follow when adding new agents
or memory operations.
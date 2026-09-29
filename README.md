# 🎓 Sahrdaya Silver Jubilee AI Knowledge Engine (SSJ-V3)

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![Ollama](https://img.shields.io/badge/Ollama-qwen3:8b-black.svg?logo=ollama)](https://ollama.ai)
[![RAG](https://img.shields.io/badge/RAG-Graph%20%2B%20Hybrid%20BM25-orange.svg)]()
[![Architecture](https://img.shields.io/badge/Architecture-Clean%20Production-1e40af.svg)]()

An enterprise-grade, offline-capable, and privacy-first **Retrieval-Augmented Generation (RAG)** knowledge engine and conversational assistant built for the **Sahrdaya College of Engineering & Technology Silver Jubilee Celebrations (2002–2027)**.

The system combines **Obsidian Graph Traversal**, **BM25 + TF-IDF Hybrid Search**, **Multi-Layer Guardrails**, a **Streaming Think Filter**, and a **Production Blue & White Interface** that communicates directly with a remote **Ollama (`qwen3:8b`)** LAN instance.

---

## 📑 Table of Contents

1. [High-Level Architecture](#-high-level-architecture)
2. [End-to-End Execution Flow](#-end-to-end-execution-flow)
3. [Core Subsystems & Technical Details](#-core-subsystems--technical-details)
   - [1. Obsidian Knowledge Vault & Graph Engine](#1-obsidian-knowledge-vault--graph-engine)
   - [2. Hybrid Retrieval Engine (BM25 + Vector)](#2-hybrid-retrieval-engine-bm25--vector)
   - [3. Multi-Layer Guardrails](#3-multi-layer-guardrails)
   - [4. Remote Ollama Client & Streaming Think Filter](#4-remote-ollama-client--streaming-think-filter)
   - [5. Production Blue & White User Interface](#5-production-blue--white-user-interface)
4. [Project Directory Layout](#-project-directory-layout)
5. [Knowledge Base Organization](#-knowledge-base-organization)
6. [REST & SSE API Reference](#-rest--sse-api-reference)
7. [Installation & Setup Guide](#-installation--setup-guide)
8. [Configuration & Environment Variables](#-configuration--environment-variables)
9. [Troubleshooting & Best Practices](#-troubleshooting--best-practices)

---

## 🏛️ High-Level Architecture

The platform is structured into modular layers, separating presentation, retrieval orchestration, graph traversal, and inference:

```mermaid
flowchart TD
    subgraph ClientLayer["🖥️ Production Client Layer"]
        UI["Single Page Application (index.html)"]
        CSS["Collegiate Blue & White Theme (style.css)"]
        JS["State & SSE Client Engine (app.js)"]
    end

    subgraph ServerLayer["⚡ Backend API Gateway (FastAPI)"]
        API["FastAPI App (app/server/main.py)"]
        Router["REST & SSE Endpoints (app/server/api.py)"]
        Config["Pydantic Settings (app/config.py)"]
    end

    subgraph RAGLayer["🧠 Retrieval & Graph Engine"]
        Guard["Guardrails Manager (app/rag/guardrails.py)"]
        Retriever["Hybrid Retriever (app/rag/hybrid_retriever.py)"]
        VectorStore["Hybrid Vector Store: BM25 + TF-IDF (app/rag/vector_store.py)"]
        GraphEngine["Knowledge Graph Builder (app/parser/graph_builder.py)"]
        Chunker["Markdown Chunker (app/parser/chunker.py)"]
        VaultLoader["Obsidian Vault Loader (app/parser/obsidian_loader.py)"]
    end

    subgraph DataLayer["📁 Knowledge Base (Markdown)"]
        Vault[("obsidian_vault/\n29 Notes · 9 Categories\n129 Chunks · 166 Links")]
    end

    subgraph InferenceLayer["🤖 Remote Inference (Ollama)"]
        OllamaClient["Ollama Client (app/ollama/client.py)"]
        ThinkFilter["Streaming Think Filter (Regex & FSM)"]
        LLM[("Remote Ollama Host\n100.117.204.55:11434\nModel: qwen3:8b")]
    end

    UI <--> |HTTP / SSE Streams| Router
    Router --> Config
    Router --> Guard
    Router --> Retriever
    Retriever --> VectorStore
    Retriever --> GraphEngine
    GraphEngine --> VaultLoader
    VectorStore --> Chunker
    Chunker --> VaultLoader
    VaultLoader --> Vault
    Router --> OllamaClient
    OllamaClient --> ThinkFilter
    ThinkFilter <--> |JSON Stream| LLM
```

---

## 🔄 End-to-End Execution Flow

When an attendee or guest submits a query, the system follows a deterministic pipeline to guarantee factual grounding and sub-second retrieval:

```mermaid
sequenceDiagram
    autonumber
    actor User as Campus Guest
    participant UI as Web Client (app.js)
    participant API as FastAPI Router (/api/chat)
    participant Guard as Guardrails Manager
    participant Retriever as Hybrid Retriever
    participant Graph as Knowledge Graph (NetworkX)
    participant Ollama as Remote Ollama (qwen3:8b)

    User->>UI: Types inquiry & clicks Send
    UI->>API: POST /api/chat {message, history}
    API->>Guard: Validate query boundary

    alt Festive Greeting
        Guard-->>API: Instant greeting response
        API-->>UI: SSE Event: start -> chunk -> end
    else Out-of-Scope Query
        Guard-->>API: Politely deflect outside college scope
        API-->>UI: SSE Event: deflection chunk -> end
    else Valid Jubilee Query
        API->>Retriever: query(text, top_k=4)
        Retriever->>Retriever: BM25 + TF-IDF Vector scoring
        Retriever->>Graph: Traverse 1-hop connected neighbors
        Graph-->>Retriever: Injected related context chunks
        Retriever-->>API: Formatted Grounded Context + Citations
        API-->>UI: SSE Event: {"type": "start", "citations": [...]}
        API->>Ollama: POST /api/chat {model: qwen3:8b, think: false, stream: true}
        loop Streaming Response
            Ollama-->>API: Raw token chunk
            API->>API: StreamingThinkFilter suppresses <think> tags
            API-->>UI: SSE Event: {"type": "chunk", "content": token}
            UI->>UI: DOMPurify + marked render markdown in real-time
        end
        API-->>UI: SSE Event: {"type": "end", "elapsed_s": 1.2}
    end
```

---

## 🔬 Core Subsystems & Technical Details

### 1. Obsidian Knowledge Vault & Graph Engine
- **Files**: [`app/parser/obsidian_loader.py`](file:///home/workshop/jublee-chatbot/app/parser/obsidian_loader.py), [`app/parser/graph_builder.py`](file:///home/workshop/jublee-chatbot/app/parser/graph_builder.py)
- **Technology**: `networkx`, `PyYAML`, Regular Expressions.
- **How it works**:
  1. The loader reads all `.md` documents in `obsidian_vault/`, parsing YAML frontmatter headers (e.g., `title`, `tags`, `category`, `aliases`).
  2. Extracts all internal wiki-style connections: `[[Target Note]]` or `[[Target Note|Custom Anchor]]`.
  3. Builds a directed multigraph using **NetworkX** where nodes represent notes and edges represent explicit thematic associations.
  4. **Graph-Augmented Retrieval (1-Hop Traversal)**: When a chunk from note $A$ is selected via lexical or vector search, the engine queries the graph for all neighboring notes linked to $A$ (e.g., `Inauguration` links to `Chief Guests` and `Main Auditorium`). Their summaries are injected directly into the LLM context prompt, eliminating isolated knowledge silos.

---

### 2. Hybrid Retrieval Engine (BM25 + Vector)
- **Files**: [`app/parser/chunker.py`](file:///home/workshop/jublee-chatbot/app/parser/chunker.py), [`app/rag/vector_store.py`](file:///home/workshop/jublee-chatbot/app/rag/vector_store.py), [`app/rag/hybrid_retriever.py`](file:///home/workshop/jublee-chatbot/app/rag/hybrid_retriever.py)
- **Chunking Strategy**:
  - `MarkdownChunker` splits notes on structural header boundaries (`#`, `##`, `###`) to preserve topical integrity.
  - Chunks retain their structural path (e.g., `Jubilee Schedule > Day 1 > Inauguration Ceremony`) as metadata.
  - Sliding window overlap (50 tokens) prevents sentence truncation across chunk borders.
- **Dual Retrieval Mechanics**:
  - **BM25 (RankBM25)**: Computes frequency-penalized keyword matches. Ideal for exact proper nouns, room numbers (e.g., `Room 302`), dates (`October 24`), and specific event names (`Hackathon 2027`).
  - **TF-IDF Vector Space**: Scored using sub-linear term frequency scaling and Cosine Similarity. Provides semantic matching without requiring a dense embedding model on the inference server.
  - **Hybrid Fusion**:
    $$\text{Score}(d, q) = \alpha \cdot \text{Sim}_{\text{vector}}(d, q) + (1 - \alpha) \cdot \text{Score}_{\text{BM25}}(d, q)$$
    Configurable via `HYBRID_SEARCH_ALPHA` (default: `0.5`).

---

### 3. Multi-Layer Guardrails
- **File**: [`app/rag/guardrails.py`](file:///home/workshop/jublee-chatbot/app/rag/guardrails.py)
- **Design Objective**: Prevent hallucinations, protect against prompt injection, and politely keep conversations strictly on campus-related subjects.
- **Layers**:
  1. **Greeting & Courtesy Filter**: Catches greetings like *"Hi"*, *"Good morning"*, *"Namaskaram"* and produces an instant warm welcome message in $<1\text{ms}$ with zero LLM overhead.
  2. **Boundary Gatekeeper**: Pattern-matches and detects off-topic queries (e.g., general programming requests, world politics, medical prescriptions, stock advice). Deflects them politely:
     > *"I am the official Sahrdaya Silver Jubilee Assistant. I can only assist with questions regarding Sahrdaya College of Engineering & Technology, our 25-year history, jubilee schedules, events, and campus facilities."*
  3. **Context Grounding Rule**: Injects a strict system prompt constraint into `qwen3:8b`, demanding that answers rely solely on the supplied context and explicitly state when information is unavailable.

---

### 4. Remote Ollama Client & Streaming Think Filter
- **File**: [`app/ollama/client.py`](file:///home/workshop/jublee-chatbot/app/ollama/client.py)
- **Remote Host**: `http://100.117.204.55:11434` (configurable via `.env`).
- **Model**: `qwen3:8b`.
- **Reasoning / Think-Tag Suppression**:
  - `qwen3:8b` natively emits internal chain-of-thought tokens inside `<think>...</think>` tags.
  - To provide immediate, clean production responses, the engine suppresses thinking mode on two independent layers:
    1. **API Parameter**: Passes `"think": False` in the Ollama request payload.
    2. **Stateful Streaming Filter (`StreamingThinkFilter`)**: A finite-state buffer tracks partial tag boundaries across streaming token chunks, buffering and stripping any `<think>...</think>` content before tokens are emitted to the client.
    3. **Client-Side Fallback Sanitizer**: `app.js` runs a regex pass on accumulated text to guarantee that no raw tags ever reach the user's screen.

---

### 5. Production Blue & White User Interface
- **Files**: [`app/static/index.html`](file:///home/workshop/jublee-chatbot/app/static/index.html), [`app/static/css/style.css`](file:///home/workshop/jublee-chatbot/app/static/css/style.css), [`app/static/js/app.js`](file:///home/workshop/jublee-chatbot/app/static/js/app.js)
- **Aesthetic**: Executive collegiate Blue & White palette inspired by modern AI conversational interfaces (ChatGPT/Claude).
- **Core Elements**:
  - **Left Sidebar**:
    - Sahrdaya crest logo and jubilee branding.
    - **`+ New Chat`** button with `⌘K` / `Ctrl+K` keyboard shortcut.
    - Scrollable conversation history grouped with local persistence in `localStorage`.
    - Active conversation indicator with soft ice-blue tint and royal blue accent bar.
    - Status footer: **`Campus Knowledge Portal`** · `Silver Jubilee 2002 – 2027`.
  - **Main Chat Canvas**:
    - Clean top navigation bar displaying consultation title and **`Official Jubilee Guide`** verified badge.
    - Welcome Hero screen with 4 prompt starter cards (*Day 1 Schedule*, *Chief Guests*, *College Heritage*, *Competitions*).
    - User message bubbles rendered in vibrant royal blue gradient (`#2563eb` $\to$ `#1d4ed8`).
    - Assistant message bubbles rendered in crisp white cards with deep navy headings and full markdown support (tables, lists, blockquotes, code blocks).
    - **`📖 Sources (N)`** interactive drawer pill to inspect grounded reference notes without UI clutter.
    - Action bar: Instant clipboard **Copy** with confirmation and **Read Aloud (Web Speech API TTS)**.
  - **Input Box**:
    - Floating white card with royal blue focus ring (`rgba(37, 99, 235, 0.14)`).
    - Auto-growing textarea up to 160px.
    - Dual-state action button: **Send** arrow when typing, and **Stop** square when streaming.

---

## 📁 Project Directory Layout

```
jublee-chatbot/
├── app/
│   ├── config.py                  # Pydantic Settings & environment variable configuration
│   ├── ollama/
│   │   ├── __init__.py
│   │   └── client.py              # Ollama REST client & StreamingThinkFilter
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── chunker.py             # Header-aware markdown chunking
│   │   ├── graph_builder.py       # NetworkX knowledge graph & [[WikiLink]] extractor
│   │   └── obsidian_loader.py     # Obsidian vault reader & YAML frontmatter parser
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── guardrails.py          # Intent classification & boundary protection
│   │   ├── hybrid_retriever.py    # Master retriever combining Graph + BM25 + Vector
│   │   └── vector_store.py        # In-memory BM25 index & TF-IDF vector matrix
│   ├── server/
│   │   ├── __init__.py
│   │   ├── api.py                 # FastAPI route handlers & SSE streaming generator
│   │   └── main.py                # ASGI application entrypoint & static mount
│   └── static/
│       ├── css/
│       │   └── style.css          # Collegiate Blue & White production stylesheet
│       ├── images/
│       │   ├── logo.png           # Sahrdaya crest logo (PNG)
│       │   └── logo.webp          # High-efficiency webp crest logo
│       ├── js/
│       │   └── app.js             # Modular chat engine, session manager, & SSE handler
│       └── index.html             # Clean production single-page application (SPA)
├── obsidian_vault/                # Knowledge Base (29 markdown records across 9 folders)
│   ├── Administration/            # College leadership, management, and steering committees
│   ├── Campus_and_Venues/         # Auditoriums, seminar halls, dining, sports complex
│   ├── Competitions_and_Registration/ # Hackathons, robotics expos, guidelines, passes
│   ├── Departments/               # BME, Biotech, CSE, ECE, Civil, Mechanical
│   ├── Dignitaries/               # Chief guests, keynote speakers, alumni awardees
│   ├── FAQs_and_Rules/            # Dress code, code of conduct, entry rules
│   ├── History/                   # 2002 founding, 25-year timeline, NAAC & NBA accreditations
│   ├── Jubilee/                   # Day 1, 2, and 3 event timelines, inaugural ceremony
│   └── Index.md                   # Central root navigation index
├── .env                           # Active environment configuration
├── .env.example                   # Template environment variables
├── requirements.txt               # Pinned Python package dependencies
├── run.py                         # Production server launcher with CLI argument parser
└── README.md                      # System architecture and operational manual
```

---

## 📚 Knowledge Base Organization

The knowledge base in [`obsidian_vault/`](file:///home/workshop/jublee-chatbot/obsidian_vault) contains **29 curated markdown documents** organized into 9 categories:

| Category Folder | Key Documents | Content Summary |
|---|---|---|
| `Jubilee/` | `Day1_Schedule.md`, `Day2_Schedule.md`, `Day3_Schedule.md`, `Inauguration.md`, `Cultural_Concert.md` | Minute-by-minute timeline, lamp lighting ceremony, cultural performances, pro-shows. |
| `Dignitaries/` | `Chief_Guests.md`, `Keynote_Speakers.md`, `Alumni_Honorees.md` | Profiles of ISRO scientists, university chancellors, industrial leaders, and honored alumni. |
| `History/` | `Founding_Story.md`, `Accreditations.md`, `25_Year_Milestones.md` | Established in 2002, NAAC 'A' Grade, NBA accredited programs, institutional milestones. |
| `Departments/` | `Biomedical_Engineering.md`, `Biotechnology.md`, `Computer_Science.md`, `Electronics_ECE.md` | Department achievements, patented research, student innovations, laboratory showcases. |
| `Campus_and_Venues/` | `Auditoriums.md`, `Open_Air_Theatre.md`, `Campus_Map.md`, `Dining_and_Refreshments.md` | Venue capacities, parking zones, food courts, registration counters. |
| `Competitions_and_Registration/` | `Hackathon_24h.md`, `Robotics_Expo.md`, `Registration_Guidelines.md` | Prize pools, rules, submission deadlines, judging criteria, delegate passes. |
| `Administration/` | `Executive_Leadership.md`, `Steering_Committee.md`, `Helpdesk_Contacts.md` | Patron, Executive Director, Principal, organizing convenors, emergency contacts. |
| `FAQs_and_Rules/` | `General_FAQs.md`, `Visitor_Guidelines.md`, `Security_and_Parking.md` | Wi-Fi access, dress codes, ID requirements, transport schedules. |
| Root | `Index.md` | Central navigation index linking all major hubs via `[[WikiLinks]]`. |

---

## 📡 REST & SSE API Reference

### 1. Chat Stream (`POST /api/chat`)
Streams LLM tokens back to the client using **Server-Sent Events (SSE)**.

- **Request Body**:
  ```json
  {
    "message": "Who is the Chief Guest for the Inauguration?",
    "history": [
      {"role": "user", "content": "Hello"},
      {"role": "assistant", "content": "Welcome to Sahrdaya Silver Jubilee!"}
    ],
    "think": false
  }
  ```

- **Response Stream (`text/event-stream`)**:
  ```http
  data: {"type": "start", "citations": [{"note_title": "Chief Guests", "heading_path": "Inauguration", "score": 0.88, "preview": "Dr. A. S. Kiran, former Chairman of ISRO..."}]}

  data: {"type": "chunk", "content": "The "}
  data: {"type": "chunk", "content": "Chief "}
  data: {"type": "chunk", "content": "Guest "}
  data: {"type": "chunk", "content": "is Dr. A. S. Kiran..."}

  data: {"type": "end", "elapsed_s": 0.82, "citations": [...]}
  ```

---

### 2. System Status (`GET /api/status`)
Reports current connectivity status, active model, and knowledge vault metrics.

- **Response (`200 OK`)**:
  ```json
  {
    "app": "Sahrdaya Jubilee AI (SSJ-V3)",
    "status": "ready",
    "ollama": {
      "base_url": "http://100.117.204.55:11434",
      "active_model": "qwen3:8b",
      "health": {
        "status": "online",
        "latency_ms": 2,
        "version": "0.18.2"
      }
    },
    "vault": {
      "total_notes": 29,
      "total_chunks": 129,
      "total_links": 166
    },
    "config": {
      "temperature": 0.2,
      "thinking": false,
      "strict_mode": true
    }
  }
  ```

---

### 3. Live Model Catalog (`GET /api/models`)
Queries the remote Ollama server tags endpoint to discover all pulled models.

- **Response (`200 OK`)**:
  ```json
  {
    "models": [
      {"name": "qwen3:8b", "size": 5242880000, "modified_at": "2026-09-17T08:00:00Z"}
    ],
    "active": "qwen3:8b"
  }
  ```

---

### 4. Dynamic Configuration Update (`POST /api/config`)
Allows runtime updates to the Ollama endpoint, model name, and generation parameters without server restarts.

- **Request Body**:
  ```json
  {
    "ollama_base_url": "http://100.117.204.55:11434",
    "ollama_model": "qwen3:8b",
    "ollama_thinking": false,
    "temperature": 0.2,
    "strict_college_guardrail": true
  }
  ```

---

### 5. Re-index Knowledge Vault (`POST /api/reindex`)
Hot-reloads all `.md` files in `obsidian_vault/`, re-chunks them, and rebuilds the BM25 index and knowledge graph in $<50\text{ms}$.

- **Response (`200 OK`)**:
  ```json
  {
    "message": "Knowledge vault re-indexed successfully",
    "stats": {
      "total_notes": 29,
      "total_chunks": 129,
      "total_links": 166
    }
  }
  ```

---

### 6. Inline Predictive Autocomplete & Smart Compose (`GET /api/autocomplete`)
Provides real-time next-token and multi-word sentence continuations for the chatbox with sub-millisecond local intent lookup, dynamic Obsidian vault entity matching, and warm-VRAM LLM fallback.

- **Query Parameters**:
  - `q` (string): The current text typed into the chat textbox.

- **Response (`200 OK`)**:
  ```json
  {
    "query": "when is the silver jubilee",
    "continuation": " celebration? (Saturday, 26 Sept 2026, 2:30 PM)",
    "full_text": "when is the silver jubilee celebration? (Saturday, 26 Sept 2026, 2:30 PM)",
    "enabled": true
  }
  ```

---

## 🚀 Installation & Setup Guide

### 1. Prerequisites
- **Python**: Version 3.10 or higher.
- **Operating System**: Linux, macOS, or Windows.
- **Ollama**: An accessible Ollama instance on your local machine or local area network (LAN).

---

### 2. Setup Virtual Environment
```bash
# Navigate to the project root
cd jublee-chatbot

# Create a dedicated virtual environment
python3 -m venv venv

# Activate the virtual environment
# On Linux / macOS:
source venv/bin/activate
# On Windows:
# .\venv\Scripts\activate
```

---

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### 4. Configure Environment
Copy the example environment template and review your settings:
```bash
cp .env.example .env
```

Ensure your `.env` contains the remote or local Ollama IP:
```ini
OLLAMA_BASE_URL=http://100.117.204.55:11434
OLLAMA_MODEL=qwen3:8b
OLLAMA_THINKING=false
APP_PORT=8000
```

---

### 5. Launch the Server
Start the application using the launcher script:
```bash
python3 run.py
```

Optional CLI overrides:
```bash
# High-concurrency crowd deployment (multi-worker for festivals & kiosks)
python3 run.py --workers 4 --port 8000

# Run with custom port, remote Ollama host, and smart compose autocomplete toggle
python3 run.py --port 8080 --ollama-url http://100.117.204.55:11435 --model qwen3:8b --no-thinking --enable-autocomplete
```

When started, access the application in your browser:
- **Local Machine**: [http://localhost:8000](http://localhost:8000)
- **Campus / LAN Network**: `http://<YOUR_LOCAL_IP>:8000` (printed in the terminal banner)

---

## ⚙️ Configuration & Environment Variables

All parameters can be set in `.env` or passed via system environment variables:

| Variable | Type | Default Value | Description |
|---|---|---|---|
| `APP_VERSION` | String | `2.2.0` | Application version displayed across UI, API, and assets |
| `RATE_LIMIT_ENABLED` | Boolean | `true` | When true, enforces per-client IP sliding-window rate limiting to protect against crowd surges. |
| `RATE_LIMIT_CHAT_PER_MINUTE` | Integer | `30` | Maximum `/api/chat` requests allowed per minute per client IP (returns HTTP 429 when breached). |
| `RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE` | Integer | `120` | Maximum `/api/autocomplete` requests allowed per minute per client IP. |
| `QUEUE_MAX_CONCURRENT` | Integer | `8` | Maximum simultaneous Ollama GPU generation slots before queuing subsequent requests. |
| `QUEUE_MAX_DEPTH` | Integer | `30` | Maximum requests allowed to wait in the FIFO inference queue before returning HTTP 503. |
| `QUEUE_TIMEOUT_SECONDS` | Float | `45.0` | Maximum time a request can wait in the inference queue before failing fast. |
| `ENABLE_SETTINGS` | Boolean | `false` | When true, enables the Debug & Dev Settings cog and modal in the Web UI. Set to `false` in production. |
| `ENABLE_HOME_BUTTON` | Boolean | `true` | When true, displays the Home button in the header bar allowing users to exit/reset chat conversations back to the home screen. Set to `false` to turn off. |
| `ENABLE_SIDEBAR_HOME` | Boolean | `false` | When true, displays the Home button on the left sidebar above New Chat. Set to `false` (default) to hide. |
| `ENABLE_AUTOCOMPLETE` | Boolean | `true` | When true, enables real-time inline predictive ghost autocomplete (Smart Compose) in the chat input. |
| `HOME_URL` | String | `""` | Optional custom/external URL for the Home button. If left blank, clicking Home resets the chat view back to the welcome/start screen. |
| `OLLAMA_MODEL` | String | `qwen3:8b` | LLM model identifier on the Ollama host (e.g., `qwen3:8b`, `llama3.1:8b`, `mistral:7b`, `deepseek-r1:8b`) |
| `OLLAMA_BASE_URL` | String | `http://100.117.204.55:11435` | Network address of the Ollama inference server |
| `OLLAMA_EMBED_MODEL` | String | `nomic-embed-text` | Embedding model identifier for vector store indexing |
| `OLLAMA_THINKING` | Boolean | `false` | When false, suppresses internal reasoning delays for direct fast responses |
| `TEMPERATURE` | Float | `0.2` | Sampling temperature (lower = more factual/deterministic, higher = creative) |
| `OLLAMA_NUM_PREDICT` | Integer | `512` | Maximum tokens per generated response (alias: `MAX_TOKENS`) |
| `OLLAMA_NUM_CTX` | Integer | `4096` | Context window size in tokens allocated on the Ollama host |
| `TOP_K_CHUNKS` | Integer | `5` | Number of context chunks retrieved per query |
| `HYBRID_ALPHA` | Float | `0.65` | Weight between Vector similarity (1.0) and BM25 keywords (0.0) |
| `GRAPH_EXPANSION_DEPTH` | Integer | `1` | Knowledge graph traversal hops (alias: `GRAPH_HOPS`) |
| `MIN_SIMILARITY_SCORE` | Float | `0.25` | Minimum cosine similarity threshold for vector retrieval |
| `CACHE_TTL_SECONDS` | Float | `7200.0` | In-memory response cache time-to-live in seconds (2 hours) |
| `STRICT_COLLEGE_GUARDRAIL` | Boolean | `true` | When true, rejects queries outside the college & jubilee scope |
| `COLLEGE_NAME` | String | `Sahrdaya College...` | Official college name for prompts and boundaries |
| `APP_TITLE` | String | `College Jubilee AI Assistant` | Web interface and API header title |
| `HOST` | String | `0.0.0.0` | Bind IP for the FastAPI server (alias: `APP_HOST`) |
| `PORT` | Integer | `8000` | HTTP port for the FastAPI server (alias: `APP_PORT`) |
| `REPORT_EMAIL` | String | `coderclub@sahrdaya.ac.in` | Support email address for 'Report Issue' buttons (alias: `REPORT_ISSUE_EMAIL`, `MAILTO_EMAIL`) |
| `REPORT_EMAIL_SUBJECT` | String | `Jubilee AI Assistant - Issue Report` | Default email subject line for issue report links |

---

## 🛠️ Troubleshooting & Best Practices

### 1. Ollama Connection Issues
- **Symptom**: Sidebar footer shows *"Campus Knowledge Portal · Offline"*.
- **Fix**:
  1. Confirm the host machine running Ollama has network exposure enabled:
     ```bash
     # Linux / macOS
     OLLAMA_HOST=0.0.0.0:11434 ollama serve
     ```
  2. Ping the host from the chatbot machine:
     ```bash
     curl http://100.117.204.55:11434/api/tags
     ```
  3. Ensure no firewall (UFW / Windows Defender) is blocking TCP port `11434`.

---

### 2. Updating Campus Knowledge Without Restarting
- **Workflow**:
  1. Edit, add, or delete any `.md` file in `obsidian_vault/`.
  2. In the web interface, click the **Settings Cog (⚙️)** in the sidebar footer and click **"Sync Knowledge Vault"**, or send a POST request:
     ```bash
     curl -X POST http://localhost:8000/api/reindex
     ```
  3. The knowledge graph and BM25 index reload instantly with zero downtime.

---

### 3. Production Deployment with systemd
To run the server continuously in production as a Linux systemd service:

```ini
# /etc/systemd/system/jubilee-chatbot.service
[Unit]
Description=Sahrdaya Silver Jubilee AI Knowledge Engine
After=network.target

[Service]
User=workshop
WorkingDirectory=/home/workshop/jublee-chatbot
ExecStart=/home/workshop/jublee-chatbot/venv/bin/python3 run.py
Restart=always
RestartSec=3
EnvironmentFile=/home/workshop/jublee-chatbot/.env

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable jubilee-chatbot
sudo systemctl start jubilee-chatbot
```

---

## 📜 License & Credits

- **Institution**: [Sahrdaya College of Engineering & Technology](https://sahrdaya.ac.in), Kodakara, Thrissur, Kerala.
- **Event**: Sahrdaya Silver Jubilee Celebrations (2002–2027).
- **Core Engine**: Built with FastAPI, NetworkX, BM25, and Ollama.

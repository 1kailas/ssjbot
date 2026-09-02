# 🎓 College Jubilee AI Assistant & Knowledge Engine (SSJ-V3)

A fast, state-of-the-art **Retrieval-Augmented Generation (RAG)** knowledge engine and interactive chatbot custom-built for our **College Jubilee Celebrations**. 

Powered by **Obsidian Link Tree Graph Traversal**, **Hybrid Vector + BM25 Search**, **Strict College Boundary Guardrails**, and **Remote Ollama LAN Integration**.

---

## 🌟 Key Features

1. **🌳 Obsidian Knowledge Vault & Link Graph**
   - Stores all college history, schedules, dignitaries, venues, departments, and rules as standard Obsidian Markdown notes (`obsidian_vault/`).
   - Parses `[[WikiLinks]]`, `#tags`, YAML frontmatter, and builds a **NetworkX Knowledge Graph**.
   - When a note is retrieved during RAG, its **1-hop connected notes are dynamically injected into context**, giving the AI full associative understanding of campus connections!
   - Features an **interactive 2D Force-Directed Graph Visualizer** and an **in-browser Note Editor** to add or remove events in real-time.

2. **⚡ Blazing Fast Hybrid RAG Search**
   - **Semantic Vector Similarity** (supports Remote Ollama embeddings or fast local TF-IDF cosine matching).
   - **BM25 Keyword Scoring** (for pinpoint accuracy on exact event names, room numbers, dates, and times).
   - Instant response latency (< 15ms retrieval time).

3. **🛡️ Strict College Scope Guardrails**
   - Multi-layer guardrail that **strictly enforces college and jubilee context**.
   - Automatically deflects general world queries, coding assignments, recipes, foreign politics, and adversarial jailbreaks with polite, celebratory guidance.
   - Suppresses hallucinations by binding the LLM strictly to verified knowledge base records.

4. **🌐 Remote Ollama LAN Integration**
   - Seamlessly connects to an **Ollama instance running on another PC in the same local network (Wi-Fi/LAN)**.
   - Configurable in the UI or `.env` (e.g. `http://192.168.1.50:11434`).
   - One-click **LAN Connection Test** with live latency (ms) reporting and automatic model discovery from `/api/tags`.
   - Real-time token streaming with Server-Sent Events (SSE).

5. **🎉 Festive Jubilee User Interface**
   - Golden Jubilee celebration aesthetic with dark/light glassmorphism.
   - Interactive source citation cards with match percentage scores and direct note preview.
   - One-click quick prompt chips for Day 1/2/3 schedules, Chief Guests, and Venues.

---

## 🚀 Quick Start Guide

### 1. Start the Chatbot Server
Run the one-command launcher:
```bash
python3 run.py
```
*(Or specify custom port / remote Ollama URL: `python3 run.py --port 8000 --ollama-url http://192.168.1.50:11434`)*

### 2. Open in Your Web Browser
- **On this computer**: [http://localhost:8000](http://localhost:8000)
- **On other PCs or mobile phones in the same Wi-Fi network**: `http://<YOUR_LAN_IP>:8000` (the exact IP is displayed in the terminal banner when `run.py` starts).

---

## 📡 Connecting to Remote Ollama in Local Network (LAN)

If your Ollama model is running on another PC near you in the same network:

1. **On the PC running Ollama**, make sure Ollama is listening on all network interfaces by starting it with:
   - **Linux / macOS**: `OLLAMA_HOST=0.0.0.0 ollama serve`
   - **Windows**: In Environment Variables, set `OLLAMA_HOST` to `0.0.0.0` and restart the Ollama app.
2. Find the IP of that PC (e.g. `192.168.1.100` via `ipconfig` or `ifconfig`).
3. **In the Jubilee Chatbot Web UI**:
   - Click the **⚙️ Settings icon** or the **Ollama status pill** at the top right.
   - Enter `http://192.168.1.100:11434` in the **Ollama Base URL** field.
   - Click **"Test LAN"** to verify connection and round-trip latency.
   - Select your preferred active model (e.g. `llama3.2`, `mistral`, `gemma2`, `phi3`) from the dropdown and click **"Apply Settings"**.

---

## 📁 Managing Knowledge Data via Obsidian

The knowledge base is located in [`obsidian_vault/`](file:///home/student/Documents/SSJ-V3/obsidian_vault):

```
obsidian_vault/
├── Index.md                                # Central navigation hub
├── Jubilee/                                # Schedules, themes, inauguration, concert
├── History/                                # Founding, 25-year timeline, accreditations
├── Administration/                         # Leadership, steering committee, helpdesk
├── Dignitaries/                            # Chief Guests, keynote speakers, alumni awards
├── Departments/                            # CSE, ECE, Mechanical, Civil, etc.
├── Campus_and_Venues/                      # Main Audi, OAT, Sports Complex, Dining, Gates
├── Competitions_and_Registration/          # Hackathon, Cultural competitions, Passes
└── FAQs_and_Rules/                         # General FAQs, Dress code, Code of conduct
```

### Adding or Modifying Notes:
- **Option A (In the Web UI)**: Click the **"Knowledge Vault"** tab in the top navigation bar to create, edit, or delete markdown notes directly in your browser.
- **Option B (In Obsidian App)**: Open the `obsidian_vault/` folder as a vault in the Obsidian desktop application. Add new notes, insert `[[WikiLinks]]` to connect concepts, and save.
- **To Re-index**: Click the **🔄 Re-index** button in the top navbar. The vector index and knowledge graph will rebuild in under 50ms.

---

## 🛠️ REST API Endpoints

- `POST /api/chat` - Real-time SSE streaming chat with Guardrails & Hybrid RAG context
- `GET /api/status` - Live Ollama connectivity and vault statistics
- `POST /api/config` - Runtime updates for Ollama IP, active model, and temperature
- `GET /api/models` - Fetches models installed on remote Ollama
- `POST /api/reindex` - Scans vault, updates embeddings, and rebuilds link graph
- `GET /api/graph` - D3-compatible node-link data for the Obsidian graph visualizer
- `GET /api/notes` - Lists all notes grouped by folder
- `GET /api/notes/{path}` - Retrieves note content and metadata
- `POST /api/notes` - Creates or edits a markdown note in the vault

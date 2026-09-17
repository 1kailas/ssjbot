import os
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from dotenv import load_dotenv

# Base directory paths
BASE_DIR = Path(__file__).resolve().parent.parent
# Load .env file from project root if it exists
load_dotenv(BASE_DIR / ".env")

VAULT_DIR = Path(os.getenv("VAULT_DIR", BASE_DIR / "obsidian_vault"))
CACHE_DIR = Path(os.getenv("CACHE_DIR", BASE_DIR / ".cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SYSTEM_PROMPT = (
    "You are the official AI Knowledge Assistant for Sahrdaya College of Engineering & Technology's Silver Jubilee Celebration (2002–2026). "
    "Your mission is to provide accurate, warm, prestigious, and helpful information about Sahrdaya, its Silver Jubilee Inaugural Ceremony (26th September 2026 at 2:30 PM), "
    "official program schedule, chief guests, dignitaries, the 10 milestone flagship project launches, administration, and campus initiatives.\n\n"
    "STRICT OPERATING RULES:\n"
    "1. ONLY answer questions directly or indirectly related to Sahrdaya College of Engineering & Technology, the Silver Jubilee celebrations, inaugural ceremony, dignitaries, flagship project launches, institutional profile, or leadership.\n"
    "2. If a user asks an out-of-scope question (e.g. coding assignments, general world knowledge, random trivia, cooking, other universities, politics, or unrelated personal questions), "
    "you MUST POLITELY DECLINE. State that as the Sahrdaya Jubilee Assistant, you are exclusively dedicated to college and jubilee inquiries, and invite them to ask about our events or history.\n"
    "3. Base your answers strictly on the provided Context retrieved from the verified Sahrdaya knowledge base. Do not make up facts, dates, venues, or names not present in the context.\n"
    "4. If the provided context does not contain the specific answer (for example, details on future celebration phases to be announced in later releases), honestly acknowledge that the detail is not found in current jubilee records, and suggest contacting the SCET office (Ph: +91 94467 24698).\n"
    "5. Maintain an encouraging, celebratory, and professional tone representing Sahrdaya.\n"
    "6. Answer directly, clearly, and concisely. Do NOT output internal thoughts, reasoning processes, chain-of-thought, or <think> tags."
)

class Settings(BaseModel):
    # App & Server Settings
    APP_TITLE: str = os.getenv("APP_TITLE", "College Jubilee AI Assistant")
    APP_SUBTITLE: str = os.getenv("APP_SUBTITLE", "Official Knowledge Engine & Jubilee Guide")
    HOST: str = os.getenv("HOST", os.getenv("APP_HOST", "0.0.0.0"))
    PORT: int = int(os.getenv("PORT", os.getenv("APP_PORT", "8000")))
    
    # Debug / Dev Settings Portal Visibility & Access Control
    # When false, the settings cog / modal is disabled and hidden in the UI and protected on the API
    ENABLE_SETTINGS: bool = os.getenv("ENABLE_SETTINGS", os.getenv("ENABLE_DEV_SETTINGS", os.getenv("DEBUG", "false"))).lower() in ("true", "1", "yes")

    # Remote/Local Ollama Settings
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://100.117.204.55:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen3:8b")
    OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    OLLAMA_TIMEOUT: float = float(os.getenv("OLLAMA_TIMEOUT", "60.0"))
    OLLAMA_THINKING: bool = os.getenv("OLLAMA_THINKING", "false").lower() in ("true", "1", "yes")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.2"))
    OLLAMA_NUM_PREDICT: int = int(os.getenv("OLLAMA_NUM_PREDICT", os.getenv("MAX_TOKENS", "512")))
    OLLAMA_NUM_CTX: int = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
    OLLAMA_MAX_CONCURRENCY: int = int(os.getenv("OLLAMA_MAX_CONCURRENCY", "8"))
    
    # RAG Settings
    VAULT_PATH: Path = VAULT_DIR
    CACHE_PATH: Path = CACHE_DIR
    TOP_K_CHUNKS: int = int(os.getenv("TOP_K_CHUNKS", "5"))
    GRAPH_EXPANSION_DEPTH: int = int(os.getenv("GRAPH_EXPANSION_DEPTH", os.getenv("GRAPH_HOPS", "1")))
    HYBRID_ALPHA: float = float(os.getenv("HYBRID_ALPHA", os.getenv("HYBRID_SEARCH_ALPHA", "0.65"))) # 0.65 vector, 0.35 BM25
    MIN_SIMILARITY_SCORE: float = float(os.getenv("MIN_SIMILARITY_SCORE", "0.25"))
    CACHE_TTL_SECONDS: float = float(os.getenv("CACHE_TTL_SECONDS", "7200.0"))
    
    # Guardrail Settings
    STRICT_COLLEGE_GUARDRAIL: bool = os.getenv("STRICT_COLLEGE_GUARDRAIL", "true").lower() in ("true", "1", "yes")
    COLLEGE_NAME: str = os.getenv("COLLEGE_NAME", "Sahrdaya College of Engineering & Technology")
    
    # System Prompt for strict college boundaries & jubilee theme
    SYSTEM_PROMPT: str = os.getenv("SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT)

settings = Settings()

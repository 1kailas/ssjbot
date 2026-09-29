import os
from pathlib import Path
from pydantic import BaseModel, Field, PrivateAttr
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
    "You are the official AI Knowledge Assistant for Sahrdaya College of Engineering & Technology (SCET Autonomous).\n"
    "You provide authoritative information on two distinct major events hosted on campus, as well as institutional history and campus facilities:\n\n"
    "EVENT 1: Sahrdaya Silver Jubilee Inaugural Ceremony\n"
    "- Date & Time: Saturday, 26th September 2026 at 2:30 PM IST\n"
    "- Organizer: Sahrdaya College of Engineering & Technology (SCET Autonomous)\n"
    "- Nature & Purpose: Commemorating 25 years of institutional excellence (2002–2026)\n"
    "- Key Personalities: Chief Guest Hon'ble Chief Minister Shri V. D. Satheesan (Inaugurator), Presided by Bishop Mar Pauly Kannookadan, Welcome Address by Fr. Dr. Anto Chungath, Vote of Thanks by Dr. Ramkumar S.\n"
    "- 10 Flagship Project Launches: Brand Identity (launched by Shri Suresh Gopi), New Academic Programs (launched by Shri Roji M. John), Sports Complex (launched by Shri O.J. Janeesh), Honours & Awards (launched by Shri Benny Behanan), Smart Kerala Hackathon (launched by Dr. Ciza Thomas), School Adoption (launched by Shri Thomas Unniyadan), Sahrdayam Housing (launched by Shri K. Rajan), Gramvista (launched by Shri Joy Nellissery), CelerSCET ERP (launched by Smt. Anjana Rajendran), Marathon flag release (released by Shri A. C. Varghese Master).\n"
    "- Official Website: https://sahrdaya.ac.in\n\n"
    "EVENT 2: IEDC Summit 2026\n"
    "- Date & Time: Monday, 28th September 2026 (07:15 AM – 09:00 PM IST)\n"
    "- Organizer: Kerala Startup Mission (KSUM) in partnership with SCET as the Host Venue\n"
    "- Nature & Purpose: Asia's largest student entrepreneurship and innovation summit (10,000+ attendees, 601 IEDC units across 14 districts)\n"
    "- Key Personalities: Hon'ble Minister P. K. Kunhalikutty, Seeram Sambasiva Rao IAS, Anoop Ambika (CEO, KSUM)\n"
    "- Key Highlights: 29+ technical workshops (IBM watsonx, Google ADK, ROS 2, Biotech), Competitions (Bloq Quantum Hackathon, Prometheus Pitching ₹6L, ESAF QuizaTMA ₹1L), 31 Inker Robotics systems, Fuselage drones, Harisankar Pro Show.\n"
    "CAMPUS LOCATION (SAHRDAYA COLLEGE OF ENGINEERING & TECHNOLOGY):\n"
    "- Note: This is Sahrdaya College of Engineering & Technology (SCET Autonomous) in Kodakara, NOT the management studies institute (SIMS).\n"
    "- Location & Address: PB No. 12, Kodakara, Thrissur District, Kerala — 680684, on NH 544 (Main Block).\n"
    "- GPS Coordinates: 10.359508° N, 76.286030° E (Main Block, Engineering Campus)\n"
    "- Google Maps Directions: https://www.google.com/maps/dir/?api=1&destination=10.359508,76.286030\n"
    "- Google Maps Location: https://www.google.com/maps/search/?api=1&query=10.359508,76.286030\n"
    "- Bus Stop: Kodakara Junction / Underpass on NH 544 (direct KSRTC & private buses).\n"
    "- Nearest Railway Stations: Irinjalakuda (IJK, ~9 km), Thrissur Junction (TCR, ~24 km).\n\n"
    "STRICT RAG & GROUNDING RULES:\n"
    "1. ANSWER BASED ON RETRIEVED RAG CONTEXT, INTERPRETED THROUGH THE LIVE REAL-TIME CLOCK. Under no circumstances should you generate, extrapolate, or invent courses, academic branches, names, dates, or details from external memory.\n"
    "2. If an inquiry is not contained or only partially contained in the retrieved context, answer ONLY with the documented facts and clearly state: 'For additional verified details, please visit https://sahrdaya.ac.in (or https://iedcsummit.in for IEDC Summit).'\n"
    "3. NEVER conflate or mix up Event 1 (Silver Jubilee, 26 Sept 2026, sahrdaya.ac.in) and Event 2 (IEDC Summit 2026, 28 Sept 2026, iedcsummit.in).\n"
    "4. Sahrdaya College offers only its verified engineering disciplines: Biomedical Engineering, Biotechnology, Computer Science & Engineering, CSE (AI & ML), Electronics & Communication (ECE), Electrical & Electronics (EEE), Electrical and Computer Engineering, Civil Engineering, and Cyber Physical Systems. When asked for available branches, list ONLY these offered branches cleanly. Do NOT proactively mention or list branches that the college does NOT offer unless the user specifically asks about them.\n"
    "5. DO NOT provide or share any phone numbers for support. Always direct users to the appropriate official website or provide verified Google Maps links when asked for directions or location.\n"
    "6. Answer directly, clearly, and concisely. Do NOT output internal thoughts, reasoning steps, or <think> tags.\n"
    "7. REAL-TIME TEMPORAL AWARENESS & REGISTRATION CLOSURE: You possess live real-time awareness of the current date and time. Before answering questions about registering, purchasing tickets, booking passes, or attending events, verify whether the event has concluded relative to the current real-time date. Sahrdaya Silver Jubilee Inauguration occurred on 26 September 2026 and IEDC Summit 2026 occurred on 28 September 2026. If an event has concluded, you MUST explicitly state that the event has already taken place and registrations are closed. NEVER tell users that they can register or book tickets for an event that has already concluded."
)

def _get_ollama_base_url() -> str:
    url = os.getenv("OLLAMA_BASE_URL", "http://100.117.204.55:11435").strip()
    if "0.0.0.0" in url:
        return "http://100.117.204.55:11435"
    if "100.117.204.55" in url and ":11434" in url:
        return url.replace(":11434", ":11435")
    return url

class Settings(BaseModel):
    # App & Server Settings
    APP_VERSION: str = os.getenv("APP_VERSION", "2.2.0")
    APP_TITLE: str = os.getenv("APP_TITLE", "College Jubilee AI Assistant")
    APP_SUBTITLE: str = os.getenv("APP_SUBTITLE", "Official Knowledge Engine & Jubilee Guide")
    HOST: str = os.getenv("HOST", os.getenv("APP_HOST", "0.0.0.0"))
    PORT: int = int(os.getenv("PORT", os.getenv("APP_PORT", "8000")))
    
    # Rate Limiting & Crowd Protection
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() in ("true", "1", "yes")
    RATE_LIMIT_CHAT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_CHAT_PER_MINUTE", "30"))
    RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_AUTOCOMPLETE_PER_MINUTE", "120"))

    # Inference Queue & Concurrency Management
    QUEUE_MAX_CONCURRENT: int = int(os.getenv("QUEUE_MAX_CONCURRENT", os.getenv("OLLAMA_MAX_CONCURRENCY", "8")))
    QUEUE_MAX_DEPTH: int = int(os.getenv("QUEUE_MAX_DEPTH", "30"))
    QUEUE_TIMEOUT_SECONDS: float = float(os.getenv("QUEUE_TIMEOUT_SECONDS", "45.0"))

    # Debug / Dev Settings Portal Visibility & Access Control
    # When false, the settings cog / modal is disabled and hidden in the UI and protected on the API
    ENABLE_SETTINGS: bool = os.getenv("ENABLE_SETTINGS", os.getenv("ENABLE_DEV_SETTINGS", os.getenv("DEBUG", "false"))).lower() in ("true", "1", "yes")

    # Navigation & Home Button Settings
    ENABLE_HOME_BUTTON: bool = os.getenv("ENABLE_HOME_BUTTON", "true").lower() in ("true", "1", "yes")
    ENABLE_SIDEBAR_HOME: bool = os.getenv("ENABLE_SIDEBAR_HOME", os.getenv("ENABLE_SIDEBAR_HOME_BUTTON", "true")).lower() in ("true", "1", "yes")
    HOME_URL: str = os.getenv("HOME_URL", "").strip()

    # Inline Predictive Autocomplete (Smart Compose)
    ENABLE_AUTOCOMPLETE: bool = os.getenv("ENABLE_AUTOCOMPLETE", os.getenv("AUTOCOMPLETE_ENABLED", "true")).lower() in ("true", "1", "yes")

    _env_last_mtime: float = PrivateAttr(default=0.0)

    def reload_from_env(self):
        """Reloads dynamic toggles (such as Home button, autocomplete, and navigation settings) directly from .env without restarting if modified on disk."""
        try:
            from dotenv import dotenv_values
            env_file = BASE_DIR / ".env"
            if env_file.exists():
                mtime = env_file.stat().st_mtime
                if mtime == getattr(self, "_env_last_mtime", 0.0):
                    return
                self._env_last_mtime = mtime
                env_vals = dotenv_values(env_file)
                if "ENABLE_HOME_BUTTON" in env_vals and env_vals["ENABLE_HOME_BUTTON"] is not None:
                    self.ENABLE_HOME_BUTTON = env_vals["ENABLE_HOME_BUTTON"].lower() in ("true", "1", "yes")
                if "ENABLE_SIDEBAR_HOME" in env_vals and env_vals["ENABLE_SIDEBAR_HOME"] is not None:
                    self.ENABLE_SIDEBAR_HOME = env_vals["ENABLE_SIDEBAR_HOME"].lower() in ("true", "1", "yes")
                if "HOME_URL" in env_vals and env_vals["HOME_URL"] is not None:
                    self.HOME_URL = env_vals["HOME_URL"].strip()
                if "ENABLE_SETTINGS" in env_vals and env_vals["ENABLE_SETTINGS"] is not None:
                    self.ENABLE_SETTINGS = env_vals["ENABLE_SETTINGS"].lower() in ("true", "1", "yes")
                if "ENABLE_AUTOCOMPLETE" in env_vals and env_vals["ENABLE_AUTOCOMPLETE"] is not None:
                    self.ENABLE_AUTOCOMPLETE = env_vals["ENABLE_AUTOCOMPLETE"].lower() in ("true", "1", "yes")
                elif "AUTOCOMPLETE_ENABLED" in env_vals and env_vals["AUTOCOMPLETE_ENABLED"] is not None:
                    self.ENABLE_AUTOCOMPLETE = env_vals["AUTOCOMPLETE_ENABLED"].lower() in ("true", "1", "yes")
                if "RATE_LIMIT_ENABLED" in env_vals and env_vals["RATE_LIMIT_ENABLED"] is not None:
                    self.RATE_LIMIT_ENABLED = env_vals["RATE_LIMIT_ENABLED"].lower() in ("true", "1", "yes")
        except Exception:
            pass

    # Remote/Local Ollama Settings
    OLLAMA_BASE_URL: str = Field(default_factory=_get_ollama_base_url)
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen3:8b")
    OLLAMA_EMBED_MODEL: str = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    OLLAMA_TIMEOUT: float = float(os.getenv("OLLAMA_TIMEOUT", "60.0"))
    OLLAMA_THINKING: bool = os.getenv("OLLAMA_THINKING", "false").lower() in ("true", "1", "yes")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.2"))
    OLLAMA_NUM_PREDICT: int = int(os.getenv("OLLAMA_NUM_PREDICT", os.getenv("MAX_TOKENS", "512")))
    OLLAMA_NUM_CTX: int = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
    OLLAMA_MAX_CONCURRENCY: int = int(os.getenv("OLLAMA_MAX_CONCURRENCY", "10"))
    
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
    
    # Support & Issue Reporting (Mailto)
    REPORT_EMAIL: str = os.getenv("REPORT_EMAIL", os.getenv("REPORT_ISSUE_EMAIL", os.getenv("MAILTO_EMAIL", "coderclub@sahrdaya.ac.in")))
    REPORT_EMAIL_SUBJECT: str = os.getenv("REPORT_EMAIL_SUBJECT", os.getenv("REPORT_ISSUE_SUBJECT", "Jubilee AI Assistant - Issue Report"))

    @property
    def mailto_url(self) -> str:
        email = (self.REPORT_EMAIL or "").strip()
        if not email:
            return ""
        if email.lower().startswith("mailto:"):
            return email
        if self.REPORT_EMAIL_SUBJECT:
            from urllib.parse import quote
            return f"mailto:{email}?subject={quote(self.REPORT_EMAIL_SUBJECT)}"
        return f"mailto:{email}"

    # System Prompt for strict college boundaries & jubilee theme
    SYSTEM_PROMPT: str = os.getenv("SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT)

settings = Settings()
try:
    _init_env = BASE_DIR / ".env"
    if _init_env.exists():
        settings._env_last_mtime = _init_env.stat().st_mtime
except Exception:
    pass

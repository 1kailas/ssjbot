import re
import asyncio
import logging
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Core Institutional Knowledge Base for Instant Zero-Latency Completions (<0.1ms)
DEFAULT_KNOWLEDGE_INTENTS: List[Tuple[str, str]] = [
    # 1. Dates & Timing (Silver Jubilee, Summit, Inauguration, Pro Show)
    ("when is the silver jubilee inaugural", "ceremony? (Sat, 26 Sept 2026, 2:30 PM IST)"),
    ("when is the silver jubilee", "celebration? (Saturday, 26 Sept 2026, 2:30 PM)"),
    ("when is the iedc summit", "2026? (Monday, 28 Sept 2026, 07:15 AM - 09:00 PM)"),
    ("when is the inaugural", "ceremony of the Silver Jubilee? (26 Sept 2026, 2:30 PM)"),
    ("when is the pro show", "by Harisankar scheduled? (28 Sept 2026 evening)"),
    ("when is the harisankar", "musical pro show? (Monday, 28 Sept 2026)"),
    ("when is the industry conclave", "vision 2030 scheduled? (Silver Jubilee Flagship)"),
    ("when is the marathon", "flag release ceremony?"),
    ("when is the registration", "deadline for IEDC Summit 2026? (20 Sept 2026)"),
    ("when is the", "Silver Jubilee inaugural ceremony? (26 Sept 2026, 2:30 PM)"),
    ("when is", "the Sahrdaya Silver Jubilee celebration? (26 Sept 2026)"),
    ("when does the", "IEDC Summit 2026 start? (07:15 AM on 28 Sept 2026)"),
    ("when will the", "Pro Show with Harisankar start? (28 Sept 2026 evening)"),
    ("when", "is the Sahrdaya Silver Jubilee inaugural ceremony?"),

    # 2. Timing & Schedule
    ("what time is the inaugural", "ceremony starting? (2:30 PM IST at Main Auditorium)"),
    ("what time is the silver jubilee", "event starting? (2:30 PM on 26 Sept 2026)"),
    ("what time is the iedc", "summit starting? (07:15 AM on 28 Sept 2026)"),
    ("what time is the pro show", "scheduled to start? (06:30 PM - 09:00 PM)"),
    ("what time is the", "Silver Jubilee inaugural ceremony? (2:30 PM IST)"),
    ("what time does", "the IEDC Summit 2026 open for registration? (07:15 AM)"),

    # 3. Location & Directions
    ("where is the silver jubilee", "inaugural ceremony held? (Sahrdaya Main Auditorium)"),
    ("where is the iedc summit", "being held? (SCET Autonomous Campus, Kodakara)"),
    ("where is the main auditorium", "located on campus?"),
    ("where is the student hostel", "located on campus?"),
    ("where is the parking", "area for vehicles during the summit?"),
    ("where is the registration desk", "located? (Campus Entry Foyer)"),
    ("where is sahrdaya", "college located? (PB No. 12, Kodakara, Thrissur on NH 544)"),
    ("where is the", "Silver Jubilee inaugural ceremony held? (Main Auditorium)"),
    ("where is", "Sahrdaya College located? (Kodakara, Thrissur on NH 544)"),
    ("where are the", "29+ technical workshops conducted across campus?"),
    ("where can i park", "my vehicle on campus during the summit?"),
    ("where", "is Sahrdaya College located? (Kodakara, Thrissur on NH 544)"),

    # 4. Dignitaries & Leadership
    ("who is the chief guest for the silver jubilee", "inauguration? (Shri V. D. Satheesan)"),
    ("who is the chief guest", "for the Silver Jubilee? (Shri V. D. Satheesan)"),
    ("who is the patron of sahrdaya", "college? (Bishop Mar Pauly Kannookadan)"),
    ("who is the patron", "of Sahrdaya College? (Bishop Mar Pauly Kannookadan)"),
    ("who is the principal of sahrdaya", "college? (Dr. Nixon Kuruvilla)"),
    ("who is the principal", "of SCET Autonomous? (Dr. Nixon Kuruvilla)"),
    ("who is the executive director", "of Sahrdaya? (Fr. Dr. Anto Chungath)"),
    ("who is performing in the pro show", "at IEDC Summit? (Harisankar Musical Live)"),
    ("who is the", "Chief Guest for the Silver Jubilee? (Shri V. D. Satheesan)"),
    ("who is", "Shri V. D. Satheesan? (Hon'ble Chief Guest & Inaugurator)"),
    ("who will inaugurate the", "Silver Jubilee celebrations? (Shri V. D. Satheesan)"),
    ("who", "is the Chief Guest for the Silver Jubilee?"),

    # 5. Program Schedule & Details
    ("what is the 15-point", "program schedule for the Silver Jubilee inauguration?"),
    ("what is the program schedule for the silver jubilee", "inaugural ceremony?"),
    ("what is the program schedule", "for the Silver Jubilee inauguration?"),
    ("what is the schedule of the iedc summit", "2026? (07:15 AM - 09:00 PM)"),
    ("what is the schedule of", "the IEDC Summit 2026?"),
    ("what is the theme of the silver jubilee", "celebrations? (2002–2026 Institutional Excellence)"),
    ("what is the industry conclave", "vision 2030 at Sahrdaya?"),
    ("what is the sahrdayam", "social housing project? (Flagship Project)"),
    ("what is the student pass", "for IEDC Summit 2026? (Kit, Badge, Lunch & Concert)"),
    ("what is the ticket price for iedc summit", "2026? (Student Pass details)"),
    ("what is the", "program schedule for the Silver Jubilee inauguration?"),
    ("what are the 10 milestone flagship projects", "of Sahrdaya Silver Jubilee?"),
    ("what are the 10 flagship projects", "of Sahrdaya Silver Jubilee?"),
    ("what are the 10", "milestone flagship projects of the Silver Jubilee?"),
    ("what are the major engineering branches", "offered at Sahrdaya?"),
    ("what are the workshops available at iedc summit", "2026? (29+ technical tracks)"),
    ("what are the", "10 milestone flagship projects of Sahrdaya Silver Jubilee?"),
    ("what is", "the Sahrdaya Silver Jubilee? (2002–2026, 25 Years of Excellence)"),
    ("what", "is the date of the Sahrdaya Silver Jubilee?"),

    # 6. Registrations & Passes (Concluded Events)
    ("how can i register for the iedc summit", "2026? (Event concluded on 28 Sept 2026; registrations closed)"),
    ("how can i register for the", "IEDC Summit 2026? (Registrations closed — event concluded)"),
    ("how can i register", "for the IEDC Summit 2026? (Registrations closed)"),
    ("how can i", "register for the IEDC Summit 2026? (Registrations closed)"),
    ("how do i register for the", "IEDC Summit 2026? (Registrations closed)"),
    ("how do i register", "for summit workshops? (Event concluded; registrations closed)"),
    ("can i register for the iedc summit", "2026? (Registrations closed — event concluded on 28 Sept 2026)"),
    ("can i register for the", "IEDC Summit 2026? (Registrations closed — event concluded)"),
    ("can i register", "for the IEDC Summit 2026? (Registrations closed)"),
    ("can i still register", "for the IEDC Summit 2026? (Registrations are closed)"),
    ("is registration open for the iedc summit", "2026? (No, registrations are closed)"),
    ("is registration open", "for the IEDC Summit 2026? (No, registrations are closed)"),
    ("how to reach sahrdaya", "college campus by bus or train? (NH 544 Kodakara)"),
    ("how to reach the campus", "from Irinjalakuda or Thrissur railway station?"),
    ("how to reach", "Sahrdaya College from Kodakara Junction?"),
    ("how to", "reach Sahrdaya College campus by road or rail?"),
    ("how", "can I register for the IEDC Summit 2026? (Registrations closed)"),

    # 7. Explorations & Inquiries (Tell me about)
    ("tell me about the sahrdaya silver jubilee", "celebrations (2002–2026)"),
    ("tell me about the iedc summit 2026", "at Sahrdaya campus"),
    ("tell me about the 10 flagship projects", "of the Silver Jubilee"),
    ("tell me about the chief guest", "Shri V. D. Satheesan"),
    ("tell me about the pro show", "by Harisankar on 28 Sept 2026"),
    ("tell me about celerscet erp", "software solution launched for the Jubilee"),
    ("tell me about celerscet", "ERP software solution launched for the Jubilee"),
    ("tell me about the", "Sahrdaya Silver Jubilee celebrations (2002–2026)"),
    ("tell me about", "the Sahrdaya Silver Jubilee celebrations (2002–2026)"),
    ("tell me", "about the CelerSCET ERP solution"),

    # 8. Facilities & Amenities
    ("is there parking space", "available on campus for vehicles?"),
    ("is there parking", "available on campus during the summit?"),
    ("is food provided with the iedc", "summit delegate pass? (Yes, official lunch included)"),
    ("is there lunch provided", "for IEDC Summit attendees?"),
    ("is there accommodation", "available for outstation summit participants?"),
    ("is there wifi", "access available on campus for attendees?"),
    ("is there", "parking space available on campus?"),
    ("can i attend the iedc summit", "workshops without registration?"),
    ("can i attend", "both the Silver Jubilee and IEDC Summit?"),
    ("can students attend the", "Silver Jubilee inaugural ceremony?"),
    ("can i", "register on the spot for IEDC Summit workshops?"),

    # 9. Entities & Programs
    ("iedc summit 2026", "Master Overview — 10,000+ delegates & 29+ workshops"),
    ("iedc summit", "2026 Master Overview — Statewide innovation summit on 28 Sept"),
    ("sahrdaya silver jubilee", "(2002–2026) — 25 Years of Institutional Excellence"),
    ("celerscet", "ERP — In-house faculty-developed enterprise solution"),
    ("harisankar", "Pro Show — Live musical performance on 28 Sept 2026"),
]

class DynamicAutocompleteEngine:
    """
    Intelligent, real-time inline predictive autocomplete engine (Smart Compose).
    Architecture:
    1. Instant Dynamic Intent & Knowledge Index (<0.1ms, zero latency, zero GPU lag).
    2. Dynamic Obsidian Vault Entity Corpus (<0.5ms).
    3. Warm-VRAM Ollama Fallback (~150ms with keep_alive: '60m').
    4. Exact Word-Boundary and Partial-Word Suffix Attachment.
    """
    def __init__(self, cache_size: int = 1000):
        self.vault_phrases: List[str] = []
        self.intent_patterns: List[Tuple[str, str]] = list(DEFAULT_KNOWLEDGE_INTENTS)
        self.canonical_intents: List[Tuple[str, str]] = self._build_canonical_intents(DEFAULT_KNOWLEDGE_INTENTS)
        self._cache: Dict[str, str] = {}
        self.cache_size = cache_size
        self._lock = asyncio.Lock()

    def _build_canonical_intents(self, raw_intents: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
        canonical = []
        seen = set()
        for prefix, cont in raw_intents:
            p_clean = prefix.strip()
            c_clean = cont.strip()
            if not p_clean or not c_clean:
                continue
            if c_clean.startswith(("?", ".", ",", "!", ")", ":", "–", "-")):
                full = p_clean + c_clean
            else:
                full = p_clean + " " + c_clean
            key = (p_clean.lower(), full.lower())
            if key not in seen:
                seen.add(key)
                canonical.append((p_clean.lower(), full))
        return canonical

    def sync_from_vault(self, all_notes: Dict[str, Any]) -> int:
        """
        Dynamically indexes clean titles, headings, questions, and key phrases
        from all Obsidian vault notes to guarantee zero-lag local completions.
        """
        phrases_set = set()
        dynamic_intents = list(DEFAULT_KNOWLEDGE_INTENTS)

        for rel_path, note in all_notes.items():
            # 1. Index note title
            title = getattr(note, "title", "").strip()
            if title:
                clean_title = title.split("/")[-1]
                clean_title = re.sub(r"\.(md|markdown)$", "", clean_title)
                clean_title = re.sub(r"^[^\w\s]+|\d+\.\s*", "", clean_title).strip()
                if len(clean_title) >= 3 and not clean_title.startswith(("http", "www")):
                    phrases_set.add(clean_title)
                    # Automatically synthesize question intents from title
                    clean_lower = clean_title.lower()
                    dynamic_intents.append((f"tell me about {clean_lower}", f"details and overview"))
                    dynamic_intents.append((f"what is {clean_lower}", f"overview and details"))

            # 2. Index headings
            if hasattr(note, "headings"):
                for h in note.headings:
                    heading_text = h.get("text", "").strip()
                    clean_h = re.sub(r"^[^\w\s\?]+|\d+\.\s*", "", heading_text).strip()
                    if 5 <= len(clean_h) <= 100:
                        phrases_set.add(clean_h)
                        # If heading is an inquiry (e.g. "How to Reach Campus", "Who is the Chief Guest")
                        clean_h_low = clean_h.lower()
                        if clean_h_low.startswith(("how to ", "where is ", "who is ", "what is ", "when is ")):
                            words = clean_h.split()
                            if len(words) >= 4:
                                prefix = " ".join(words[:3]).lower() + " "
                                cont = " ".join(words[3:])
                                dynamic_intents.append((prefix, cont))

            # 3. Index key clean sentences from note raw content
            content = getattr(note, "content", "") or getattr(note, "raw_content", "")
            if content:
                clean_content = re.sub(r"\[\[(?:[^\]\|]+\|)?([^\]]+)\]\]", r"\1", content)
                clean_content = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", clean_content)
                for line in clean_content.splitlines():
                    line = line.strip()
                    if any(ch in line for ch in ("|", "├", "─", "│", "└", "┌", "┐", "┘", "┴", "┬", "┼", "```")):
                        continue
                    line = re.sub(r"^[#*>\-\d\.:\s]+", "", line).strip()
                    line = re.sub(r"[*_`]", "", line).strip()
                    if re.search(r"\.(md|png|jpg|webp)(\s|\]|$)|^\d\d-|^[A-Z][a-zA-Z0-9_/]+/[a-zA-Z0-9_]+", line):
                        continue
                    if 10 <= len(line) <= 100 and not line.startswith(("http://", "https://")):
                        line = re.sub(r"^[A-Z][\w\s]*:\s*", "", line).strip()
                        line = re.sub(r"^[^\w\s]+", "", line).strip()
                        if len(line) >= 10:
                            phrases_set.add(line)

        # Sort longer phrases first for higher-quality completion matches
        self.vault_phrases = sorted(list(phrases_set), key=lambda p: len(p), reverse=True)
        self.intent_patterns = sorted(dynamic_intents, key=lambda item: len(item[0]), reverse=True)
        self.canonical_intents = self._build_canonical_intents(dynamic_intents)
        self._cache.clear()
        logger.info(
            f"DynamicAutocompleteEngine indexed {len(self.vault_phrases)} phrases and "
            f"{len(self.canonical_intents)} canonical instant intent patterns from vault."
        )
        return len(self.vault_phrases)

    def _find_instant_intent(self, user_text: str) -> Optional[str]:
        """
        Instant Tier-1 lookup against pre-indexed question intents & knowledge patterns (<0.05ms).
        Matches exact inquiry stems, query prefixes, and sub-word patterns with zero latency and clean word boundaries.
        """
        clean_text = user_text.strip()
        if not clean_text or len(clean_text) < 2:
            return None

        clean_lower = clean_text.lower()
        q_lower = user_text.lower()

        # Step 1: Exact prefix intent match (e.g. user typed "when is the " or "when is the")
        for p_low, full in self.canonical_intents:
            if clean_lower == p_low:
                if user_text.endswith(" "):
                    after_prefix = full[len(p_low):].lstrip()
                    return after_prefix
                else:
                    return full[len(p_low):]

        # Step 2: Canonical sentence starts with user query (respecting user whitespace)
        for p_low, full in self.canonical_intents:
            if full.lower().startswith(q_lower) and len(full) > len(user_text):
                return full[len(user_text):]

        # Step 3: Suffix / partial prefix match
        if not user_text.endswith(" "):
            for p_low, full in self.canonical_intents:
                if full.lower().startswith(clean_lower) and len(full) > len(clean_text):
                    remainder = full[len(clean_text):]
                    return remainder

        return None

    def _find_vault_continuation(self, user_text: str) -> Optional[str]:
        """
        Instant Tier-2 lookup against the dynamically indexed vault phrase corpus (<0.5ms).
        """
        text_clean = user_text.strip()
        if not text_clean or len(text_clean) < 2:
            return None

        text_lower = text_clean.lower()

        # 1. Direct prefix match across all vault note titles, headings, and lines
        for ph in self.vault_phrases:
            ph_lower = ph.lower()
            if ph_lower.startswith(text_lower) and len(ph) > len(text_clean):
                raw_cont = ph[len(text_clean):]
                words = raw_cont.strip().split()
                if words:
                    res = " ".join(words[:6])
                    res = re.sub(r"[,:;–—\s\-]+$", "", res).strip()
                    if res:
                        if raw_cont.startswith(" "):
                            res = " " + res
                        return self._format_continuation(user_text, res)

        # 2. Suffix entity match (e.g. user typed "Tell me about Celer" or "Where is Kodakara")
        words = text_clean.split()
        if words:
            last_word = words[-1].lower()
            if len(last_word) >= 4 and last_word not in ("what", "when", "where", "which", "about", "with", "from", "have"):
                for ph in self.vault_phrases:
                    ph_lower = ph.lower()
                    if ph_lower.startswith(last_word) and len(ph) > len(last_word):
                        raw_cont = ph[len(last_word):]
                        cont_words = raw_cont.strip().split()
                        if cont_words:
                            res = " ".join(cont_words[:6])
                            res = re.sub(r"[,:;–—\s\-]+$", "", res).strip()
                            if res:
                                return self._format_continuation(user_text, res)

        return None

    def _format_continuation(self, user_text: str, continuation: str) -> str:
        """
        Ensures correct spacing between user text and the autocomplete continuation,
        preventing word duplication and handling in-progress partial words.
        """
        if not continuation:
            return ""

        # Remove trailing punctuation noise (dashes, colons, commas)
        cont_clean = re.sub(r"[,:;–—\-]+$", "", continuation)
        cont_clean = cont_clean.strip('"').strip("'")
        if not cont_clean:
            return ""

        words = user_text.strip().split()
        last_word = words[-1] if words else ""

        if user_text.endswith(" "):
            # User finished a word with space: strip leading space from continuation
            cont_clean = cont_clean.lstrip()
            if last_word:
                if cont_clean.lower().startswith(last_word.lower()):
                    cont_clean = cont_clean[len(last_word):].lstrip()
                elif cont_clean.lower().startswith(f"the {last_word.lower()}"):
                    cont_clean = cont_clean[len(f"the {last_word}"):].lstrip()
            return cont_clean

        # User is typing a word (no trailing space)
        if last_word:
            c_clean = cont_clean.lstrip()
            c_words = c_clean.split(None, 1)
            first_c_word = c_words[0] if c_words else ""
            rest_c = " " + c_words[1] if len(c_words) > 1 else ""

            # If the first word of continuation starts with the partial last_word:
            # e.g. 'regist' and 'register' -> 'er'
            # e.g. 'Wh' and 'What' -> 'at'
            # e.g. 'Celer' and 'CelerSCET' -> 'SCET'
            if first_c_word.lower().startswith(last_word.lower()):
                word_remainder = first_c_word[len(last_word):]
                if not word_remainder and rest_c:
                    return rest_c
                return word_remainder + rest_c

        # Separate words: ensure leading space unless continuation starts with punctuation
        if not cont_clean.startswith((" ", ".", "?", "!", ",", "'", "-", "/")):
            return " " + cont_clean

        return cont_clean

    async def complete(self, user_text: str, ollama_client: Optional[Any] = None) -> Dict[str, str]:
        """
        Dynamically predicts the next words/continuation for what the user is typing in the chatbox.
        Sequence:
        1. Fast In-Memory LRU Cache (<0.01ms).
        2. Instant Knowledge Intent Pattern Index (<0.1ms).
        3. Dynamic Vault Entity Corpus (<0.5ms).
        4. Hot-VRAM Ollama LLM with keep_alive: '60m' (~150ms).
        """
        query = user_text or ""
        clean_q = query.strip()

        if len(clean_q) < 2:
            return {"query": query, "continuation": "", "full_text": query, "enabled": True}

        # 1. Instant Tier-1: Pre-indexed Knowledge Intent Map (<0.05ms)
        intent_match = self._find_instant_intent(query)
        if intent_match:
            return {"query": query, "continuation": intent_match, "full_text": query + intent_match, "enabled": True}

        # 2. Instant Tier-2: Direct Vault Corpus Match (<0.2ms)
        vault_match = self._find_vault_continuation(query)
        if vault_match:
            return {"query": query, "continuation": vault_match, "full_text": query + vault_match, "enabled": True}

        # 3. Fast In-Memory LRU Cache for dynamic LLM results (<0.01ms)
        cache_key = clean_q.lower()
        if cache_key in self._cache:
            cont = self._format_continuation(query, self._cache[cache_key])
            return {"query": query, "continuation": cont, "full_text": query + cont, "enabled": True}

        # 4. Tier-3: Warm-VRAM Ollama Sentence Predictor (~150ms)
        if ollama_client:
            llm_continuation = await self._predict_with_llm(clean_q, query, ollama_client)
            if llm_continuation:
                formatted = self._format_continuation(query, llm_continuation)
                self._cache_result(cache_key, llm_continuation)
                return {"query": query, "continuation": formatted, "full_text": query + formatted, "enabled": True}

        return {"query": query, "continuation": "", "full_text": query, "enabled": True}

    async def _predict_with_llm(self, text_clean: str, raw_query: str, ollama_client: Any) -> Optional[str]:
        """
        Ultra-fast non-thinking next-word completion using Ollama.
        Specifies keep_alive: '60m' so the model stays loaded in VRAM with zero disk load delay.
        """
        try:
            client = await ollama_client.get_client()
            system_instruction = (
                "You are an inline autocomplete engine for Sahrdaya College AI assistant (SCET Autonomous, Kodakara). "
                "Context: Sahrdaya Silver Jubilee (26 Sept 2026, Chief Guest Shri V. D. Satheesan, Patron Bishop Mar Pauly Kannookadan) "
                "and IEDC Summit 2026 (28 Sept 2026, 10,000+ delegates, 29+ workshops, hackathons, Pro Show Harisankar). "
                "Task: Complete what the user is typing in the chat textbox naturally.\n"
                "CRITICAL SPACING & CONTINUATION RULES:\n"
                "1. If user typed in the middle of a word (e.g. \"regist\", \"attend\"), start your completion with the rest of that word directly with NO leading space (e.g. \"er for the Summit?\", \"ance criteria?\").\n"
                "2. If user typed a complete word without a space (e.g. \"student\", \"campus\"), begin with a space (e.g. \" hostel located?\", \" facilities available?\").\n"
                "3. If user ended with a space, start directly with the next word without an extra space.\n"
                "4. Never repeat the words user already typed.\n"
                "5. Output 3 to 7 words plain text only, ending questions with '?' and statements with '.'."
            )
            payload = {
                "model": getattr(ollama_client, "model", "qwen3:8b"),
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": f"User typed: \"{raw_query}\"\nContinuation:"}
                ],
                "stream": False,
                "options": {
                    "num_predict": 16,
                    "temperature": 0.1,
                    "stop": ["\n", '"', "User typed:", "User:"]
                },
                "think": False,
                "keep_alive": "60m"
            }

            resp = await client.post(
                f"{ollama_client.base_url}/api/chat",
                json=payload,
                timeout=3.0
            )

            if resp.status_code == 200:
                data = resp.json()
                msg = data.get("message", {}).get("content", "")
                if msg:
                    msg = re.sub(r"[,:;–—\-]+$", "", msg).strip('"').strip("'")
                    if msg:
                        return msg
        except Exception as e:
            logger.debug(f"LLM completion error: {e}")

        return None

    def _cache_result(self, key: str, value: str):
        if len(self._cache) >= self.cache_size:
            self._cache.pop(next(iter(self._cache)))
        self._cache[key] = value

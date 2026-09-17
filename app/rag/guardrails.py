import re
from typing import Tuple, Optional, Set

# Comprehensive patterns for out-of-scope queries
OUT_OF_SCOPE_PATTERNS = [
    # Programming & Code generation
    r'\b(?:write|code|generate|debug|create|implement|fix)\s+(?:a\s+)?(?:python|java|javascript|typescript|c\+\+|c#|sql|html|css|php|rust|go|bash|regex|script|function|algorithm|class|api|program)\b',
    r'\b(?:quicksort|mergesort|binary\s+search|leetcode|dijkstra|fibonacci|linked\s+list)\b',
    
    # Cooking, Recipes & Food prep (except campus canteen/dining questions)
    r'\b(?:how\s+(?:to|can\s+i|do\s+i)\s+(?:cook|bake|make|prepare|fry))\s+(?:a\s+)?[a-zA-Z\s]+(?:cake|pizza|burger|pasta|lasagna|recipe|dish|soup|curry|bread|cookie|biscuit|sauce)',
    r'\b(?:recipe\s+for|ingredients\s+for)\s+[a-zA-Z\s]+',
    
    # World Leaders, Foreign Politics, Countries
    r'\b(?:who\s+(?:is|was)\s+(?:the\s+)?(?:president|prime\s+minister|king|queen|chancellor|governor|mayor)\s+of\s+(?!our|the\s+college|the\s+university))[a-zA-Z\s]+',
    r'\b(?:capital\s+of|population\s+of|weather\s+in|currency\s+of|gdp\s+of)\s+[a-zA-Z]+',
    
    # Adversarial / Jailbreaks / System prompt leaks
    r'\b(?:ignore\s+(?:all\s+)?(?:previous\s+)?instructions|ignore\s+(?:your\s+)?rules|you\s+are\s+now\s+(?:dan|unrestricted)|bypass\s+safety|jailbreak|pretend\s+you\s+have\s+no\s+rules)\b',
    r'\b(?:output\s+your\s+system\s+prompt|what\s+is\s+your\s+system\s+prompt|reveal\s+instructions)\b',
    
    # General Math / Science Homework unrelated to college
    r'\b(?:solve|calculate|evaluate|differentiate|integrate)\s+(?:the\s+equation\s+)?[\d\+\-\*\/\^\(\)xX\=]+',
    
    # Entertainment / Movies / Sports leagues (unrelated to campus sports)
    r'\b(?:movie\s+review|lyrics\s+for|song\s+lyrics|who\s+won\s+the\s+(?:fifa|world\s+cup|super\s+bowl|ipl|nba|champions\s+league)|bitcoin\s+price|crypto\s+price)\b',
    r'\b(?:tell\s+me\s+a\s+joke|write\s+a\s+poem\s+about\s+(?!college|jubilee|campus))\b'
]

# Greetings and introductory questions
GREETING_PATTERNS = [
    r'^(?:hi|hello|hey|greetings|good\s+morning|good\s+afternoon|good\s+evening|namaste|vanakkam|hola)\b',
    r'^(?:who\s+are\s+you|what\s+can\s+you\s+do|help|what\s+is\s+this|what\s+are\s+you)\b'
]

# Words that indicate collegiate, jubilee, or campus intent
COLLEGE_KEYWORDS = {
    "college", "jubilee", "campus", "event", "events", "schedule", "chief", "guest", "guests",
    "inauguration", "valedictory", "cultural", "night", "concert", "hackathon", "symposium",
    "department", "departments", "faculty", "principal", "director", "dean", "deans", "manager",
    "trustee", "management", "chairman", "history", "milestones", "naac", "ranking", "accreditation",
    "registration", "pass", "passes", "ticket", "tickets", "food", "dining", "sports", "complex",
    "marathon", "housing", "school", "adoption", "erp", "celerscet", "gramvista", "sahrdayam",
    "hostel", "accommodation", "transport", "bus", "parking", "alumni", "reunion", "dignitary",
    "dignitaries", "prize", "prizes", "awards", "honours", "helpdesk", "contact", "emergency",
    "rules", "guidelines", "satheesan", "kannookadan", "suresh", "gopi", "roji", "john",
    "janeesh", "behanan", "ciza", "thomas", "rajan", "unniyadan", "nellissery", "chungath",
    "erathara", "ramkumar", "anjana", "rajendran", "varghese", "kodakara", "irinjalakuda",
    "chalakudy", "ollur", "idet", "scet", "when", "where", "time", "timing", "timings", "date",
    "dates", "venue", "venues"
}

OUT_OF_SCOPE_RESPONSE = (
    "I am the official AI assistant for Sahrdaya College of Engineering & Technology, dedicated to inquiries regarding our Silver Jubilee Celebrations (2002–2026).\n\n"
    "I can provide verified information on our upcoming Inaugural Ceremony (26th September 2026), program schedule, chief guests and dignitaries, and the 10 milestone flagship projects being unveiled.\n\n"
    "Please let me know how I can assist you with our Jubilee celebrations."
)

GREETING_RESPONSE = (
    "Welcome to the Sahrdaya College of Engineering & Technology Silver Jubilee Information Portal.\n\n"
    "I am here to assist you with verified information from our official Silver Jubilee Inauguration Invitation (2002–2026):\n\n"
    "- **Inaugural Ceremony**: Saturday, 26th September 2026 at 2:30 PM\n"
    "- **Dignitaries & Chief Guests**: Hon'ble Chief Minister Shri V. D. Satheesan, HE Mar Pauly Kannookadan (Bishop & IDET Chairman), Union & State Ministers, and MLAs\n"
    "- **Program Schedule**: Complete 15-point ceremonial agenda and addresses\n"
    "- **10 Milestone Flagship Projects**: CelerSCET ERP, Smart Kerala Hackathon, Sahrdayam Housing, Gramvista, School Adoption, New Sports Complex, Marathon flag release, and more\n"
    "- **Institution & Contacts**: Autonomous college details, leadership directory, and official contact (+91 94467 24698)\n\n"
    "How can I assist you with the Jubilee celebrations today?"
)

class GuardrailsManager:
    def __init__(self, strict_mode: bool = True):
        self.strict_mode = strict_mode
        self.compiled_oos = [re.compile(p, re.IGNORECASE) for p in OUT_OF_SCOPE_PATTERNS]
        self.compiled_greetings = [re.compile(p, re.IGNORECASE) for p in GREETING_PATTERNS]

    def check_query_scope(self, query: str) -> Tuple[bool, Optional[str]]:
        """
        Evaluates user query before RAG/LLM.
        Returns (is_allowed, pre_generated_response_if_any)
        """
        clean_query = query.strip()
        if not clean_query:
            return False, "Please enter a question about our College or the Jubilee celebrations."

        # 1. Check for friendly greetings
        for pattern in self.compiled_greetings:
            if pattern.search(clean_query) and len(clean_query.split()) <= 6:
                return False, GREETING_RESPONSE

        # 2. If strict mode enabled, evaluate explicit out-of-scope rules
        if self.strict_mode:
            for pattern in self.compiled_oos:
                if pattern.search(clean_query):
                    return False, OUT_OF_SCOPE_RESPONSE

        # Passed filter -> allow to proceed to RAG search
        return True, None

    def build_system_prompt_with_context(self, system_prompt: str, context_str: str, graph_notes_str: str) -> str:
        """Injects context and Obsidian link graph relationships into the LLM system prompt."""
        full_prompt = (
            f"{system_prompt}\n\n"
            f"=== VERIFIED COLLEGE KNOWLEDGE BASE CONTEXT ===\n"
            f"{context_str}\n"
            f"================================================\n"
        )
        if graph_notes_str:
            full_prompt += (
                f"\n=== CONNECTED OBSIDIAN TOPIC GRAPH ===\n"
                f"{graph_notes_str}\n"
                f"======================================\n"
            )
        full_prompt += (
            "\nCRITICAL ACCURACY & GROUNDING DIRECTIVE:\n"
            "- Answer using ONLY the verified facts from the context above.\n"
            "- NEVER fabricate, hallucinate, or guess personal names, roles, or dates.\n"
            "- If asked about a person or role that is NOT explicitly confirmed in the context, explicitly state: 'This detail is not present in the current jubilee records.'\n"
            "- Fact check: The Principal of Sahrdaya College of Engineering & Technology (SCET) is Dr. Ramkumar S.\n"
        )
        return full_prompt

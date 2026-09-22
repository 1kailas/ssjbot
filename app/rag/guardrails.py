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
    r'^(?:hi+|hello+|helo+|hey+|greetings|good\s+(?:morning|afternoon|evening)|namaste|vanakkam|hola)\b',
    r'\b(?:are\s+(?:you|u)\s+(?:working|there|online|alive|active)|is\s+(?:this|it)\s+working|can\s+(?:you|u)\s+hear\s+me)\b',
    r'^(?:test(?:ing)?|ping)\b',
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
    "dates", "venue", "venues",
    # IEDC Summit & Innovation keywords
    "iedc", "ksum", "summit", "kunhalikutty", "sambasiva", "anoop", "ambika", "watsonx",
    "ibm", "google", "bloq", "quantum", "prometheus", "fablab", "inker", "fuselage",
    "rapidminer", "quizatma", "esaf", "tinkerhub", "harisankar", "vr", "ar", "xr",
    # Sustainability, sports facilities & new initiatives
    "carbon", "neutral", "sustainability", "sustainable", "green", "walkway", "medicinal",
    "biogas", "rainwater", "recycling", "swimming", "pool", "tennis", "volleyball",
    "innovator", "innovators", "map", "maps", "location", "directions", "direction"
}

OUT_OF_SCOPE_RESPONSE = (
    "I am the official AI Knowledge Assistant for Sahrdaya College of Engineering & Technology (Autonomous).\n\n"
    "I can only assist with verified information on our two major upcoming events and campus profile:\n\n"
    "1. 📅 **Sahrdaya Silver Jubilee Inaugural Ceremony (Saturday, 26th September 2026, 2:30 PM)**: Celebrating 25 years of SCET, chief guests, 15-item program agenda, and the 10 flagship project launches (visit https://sahrdaya.ac.in).\n"
    "2. 🚀 **IEDC Summit 2026 (Monday, 28th September 2026, 07:15 AM – 09:00 PM)**: Asia's largest student entrepreneurship gathering organized by KSUM and hosted at SCET, featuring 29+ workshops, hackathons, and 33+ speakers (visit https://iedcsummit.in).\n\n"
    "Please let me know which of these events or campus facilities you would like to explore."
)

GREETING_RESPONSE = (
    "Hello! Yes, I am fully operational and ready to assist you. "
    "How can I help you today regarding the Sahrdaya Silver Jubilee Celebrations or the IEDC Summit 2026?"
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
            if pattern.search(clean_query) and len(clean_query.split()) <= 8:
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
            "\nCRITICAL GROUNDING & ANTI-HALLUCINATION DIRECTIVES:\n"
            "- ANSWER EXCLUSIVELY BASED ON THE VERIFIED CONTEXT ABOVE. Do NOT use outside training data to invent, hallucinate, or extrapolate facts, courses, branches, or names not present in the context.\n"
            "- If an inquiry (such as available engineering branches, courses, or timings) is asked, list ONLY what is explicitly documented in the retrieved records. Do NOT proactively state or list branches that the college does NOT offer unless the user specifically asks about them.\n"
            "- Sahrdaya College of Engineering & Technology (SCET Autonomous) offers B.Tech only in its verified departments: Biomedical, Biotechnology, Computer Science (CSE), CSE (AI & ML), ECE, EEE, Electrical & Computer, Civil, and Cyber Physical Systems. Never hallucinate non-existent branches.\n"
            "- If any detail requested by the user is missing or not documented in the context, explicitly state that it is not documented in the college records and direct the user to https://sahrdaya.ac.in (or https://iedcsummit.in for the summit).\n"
            "- Fact check: The Principal of Sahrdaya College of Engineering & Technology (SCET) is Dr. Ramkumar S.\n"
            "- Direct questions about the Jubilee to https://sahrdaya.ac.in and IEDC Summit to https://iedcsummit.in.\n"
            "- Never provide any phone numbers.\n"
        )
        return full_prompt

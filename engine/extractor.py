import re


VAGUE_TERMS = [
    "as soon as possible",
    "user-friendly",
    "easy to use",
    "professional",
    "attractive",
    "beautiful",
    "modern",
    "simple",
    "quickly",
    "asap",
]


REQUIREMENT_PATTERNS = [
    # Project type
    r"\b(?:build|create|develop|design|make)\b.*"
    r"\b(?:website|web application|web app|mobile app|application|app)\b",

    r"\b(?:e-commerce|ecommerce|online store|online shopping)\b.*"
    r"\b(?:website|web application|web app|platform)\b",

    r"\b(?:website|web application|web app|platform)\b.*"
    r"\b(?:e-commerce|ecommerce|online store|online shopping)\b",

    # Page count and budget
    r"\b\d+\s+pages?\b",
    r"(?:₹|rs\.?\s*)\s*\d[\d,]*(?:\.\d+)?",
    r"\$\s*\d[\d,]*(?:\.\d+)?",

    # Login - positive and negative
    r"\b(?:login|log in|sign in|sign-in)\b.*"
    r"\b(?:required|needed|mandatory|optional|not required|not needed)\b",

    r"\b(?:no login|without login|login is not required)\b",
    r"\b(?:customers|users|members|students)\b.*"
    r"\b(?:sign in|sign-in|log in|login|authenticate)\b",

    # Audience
    r"\b(?:target audience|target users|target customers)\b",
    r"\b(?:for|targeting)\s+"
    r"(?:(?:college|school)\s+)?"
    r"(?:students?|customers?|users?|children|child|"
    r"businesses|business|teachers?|employees?|"
    r"developers?|beginners?)\b",

    # Technology
    r"\b(?:python|django|flask|react|angular|wordpress|streamlit)\b",

    # Platform
    r"\b(?:android|ios|iphone|ipad)\b",

    # Responsive design
    r"\bresponsive\b",
    r"\b(?:mobile phones?|smartphones?|desktops?|tablets?)\b",

    # Product search
    r"\bproduct search\b",
    r"\bsearch(?: for)? products?\b",
    r"\bfind products?\b",

    # Payments
    r"\bpayment integration\b",
    r"\bintegrate payments?\b",
    r"\bpay online\b",
    r"\b(?:make|process|accept|complete)\s+payments?\b",

    # Shopping cart
    r"\bshopping cart\b",
    r"\badd(?:ing)? products? to (?:the )?cart\b",

    # Order tracking
    r"\border tracking\b",
    r"\btrack (?:their )?orders?\b",

    # Learning platform
    r"\b(?:browse|explore|view)\s+courses?\b",
    r"\b(?:access|download|view|get)\s+study materials\b",
    r"\bstudy materials\b",

    # Admin
    r"\badmin(?:istrator)? dashboard\b",
]


def extract_sentences(request):
    """Split a client request into non-empty source sentences."""
    if not isinstance(request, str) or not request.strip():
        return []

    parts = re.split(r"(?<=[.!?])\s+|\n+", request)

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


def extract_vague_terms(request):
    """Return vague terms found in the original request."""
    if not isinstance(request, str) or not request.strip():
        return []

    found = []
    lowered = request.lower()

    for term in sorted(VAGUE_TERMS, key=len, reverse=True):
        pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"

        if re.search(pattern, lowered):
            found.append(term)

    return found


def extract_requirements(request):
    """
    Return original sentences containing recognizable requirements.

    Original sentence text is preserved for evidence traceability.
    This function identifies candidate requirement sentences; it does
    not decide whether a statement is positive, negative, or conflicting.
    """
    results = []

    for sentence in extract_sentences(request):
        if any(
            re.search(pattern, sentence, re.IGNORECASE)
            for pattern in REQUIREMENT_PATTERNS
        ):
            results.append(sentence)

    return list(dict.fromkeys(results))

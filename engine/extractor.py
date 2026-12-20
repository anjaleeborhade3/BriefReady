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


def extract_sentences(request):
    return [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|\n+", request)
        if part.strip()
    ]


def extract_vague_terms(request):
    found = []
    lowered = request.lower()

    for term in sorted(VAGUE_TERMS, key=len, reverse=True):
        pattern = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
        if re.search(pattern, lowered):
            found.append(term)

    return found


def extract_requirements(request):
    patterns = [
        r"\b(?:build|create|develop|design|make)\b.*\b(?:website|web application|web app|mobile app|application|app)\b",
        r"\b(?:e-commerce|ecommerce|online store|online shopping)\b.*\b(?:website|web application|web app|platform)\b",
        r"\b(?:website|web application|web app|platform)\b.*\b(?:e-commerce|ecommerce|online store|online shopping)\b",
        r"\b\d+\s+pages?\b",
        r"(?:₹|rs\.?\s*)\d[\d,]*(?:\.\d+)?",
        r"\$\s*\d[\d,]*(?:\.\d+)?",
        r"\blogin\s+(?:is\s+)?(?:not\s+)?required\b",
        r"\bno\s+login\b",
        r"\brequires?\s+login\b",
        r"\b(?:target audience|target users|target customers)\b",
        r"\b(?:python|django|flask|react|angular|wordpress|streamlit)\b",
        r"\b(?:for|targeting)\s+(?:college\s+)?students\b",
        r"\b(?:android|ios)\b",
        r"\bresponsive\b",
        r"\bproduct search\b",
        r"\bpayment integration\b",
    ]

    results = []

    for sentence in extract_sentences(request):
        if any(
            re.search(pattern, sentence, re.IGNORECASE)
            for pattern in patterns
        ):
            results.append(sentence)

    return list(dict.fromkeys(results))

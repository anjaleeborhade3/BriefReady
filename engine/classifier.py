import re
from .extractor import extract_requirements, extract_vague_terms


def _has_budget(text):
    pattern = r"(?:₹|rs\.?\s*)\s*\d[\d,]*(?:\.\d+)?|\$\s*\d[\d,]*(?:\.\d+)?"
    return bool(re.search(pattern, text, re.IGNORECASE))


def _has_exact_deadline(text):
    pattern = (
        r"\bby\s+(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
        r"|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
        r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|"
        r"sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"(?:\s+\d{4})?)\b"
    )
    return bool(re.search(pattern, text, re.IGNORECASE))


def classify_request(request):
    confirmed = extract_requirements(request)
    unclear = extract_vague_terms(request)
    missing = []

    if not _has_budget(request):
        missing.append("Budget")

    if not re.search(
        r"\b(target audience|target users|target customers|"
        r"college students|students|customers|users)\b",
        request,
        re.IGNORECASE
    ):
        missing.append("Target Audience")

    if not _has_exact_deadline(request):
        missing.append("Deadline")

    is_website = bool(re.search(
        r"\b(website|web application|web app)\b",
        request,
        re.IGNORECASE
    ))

    if is_website and not re.search(
        r"\b\d+\s+pages?\b", request, re.IGNORECASE
    ):
        missing.append("Page Count")

    if not re.search(
        r"\b(python|django|flask|react|angular|wordpress|streamlit)\b",
        request,
        re.IGNORECASE
    ):
        missing.append("Technology")

    if not re.search(
        r"\b(login\s+(?:is\s+)?(?:not\s+)?required|"
        r"no\s+login|requires?\s+login)\b",
        request,
        re.IGNORECASE
    ):
        missing.append("Login Requirement")

    return {
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
    }

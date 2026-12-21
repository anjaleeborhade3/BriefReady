import re

from .extractor import (
    extract_requirements,
    extract_vague_terms,
    extract_sentences,
)
from .conflicts import detect_conflicts


def _has_budget(text):
    pattern = (
        r"(?:₹|rs\.?\s*)\s*\d[\d,]*(?:\.\d+)?|"
        r"\$\s*\d[\d,]*(?:\.\d+)?"
    )
    return bool(re.search(pattern, text, re.IGNORECASE))


def _has_exact_deadline(text):
    date_pattern = (
        r"(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
        r"|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
        r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|"
        r"sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"(?:\s+\d{4})?)"
    )
    pattern = (
        rf"\b(?:deadline|due date|delivery date)\s*"
        rf"(?:(?:is|:|-)\s*)?(?:by\s+)?{date_pattern}\b|"
        rf"\bby\s+{date_pattern}\b"
    )
    return bool(re.search(pattern, text, re.IGNORECASE))

def extract_project_type(request):
    checks = [
        (
            r"\b(e-commerce|ecommerce|online store|online shopping)\b.*"
            r"\b(website|web application|web app|platform)\b",
            "E-commerce Website",
        ),
        (
            r"\b(website|web application|web app|platform)\b.*"
            r"\b(e-commerce|ecommerce|online store|online shopping)\b",
            "E-commerce Website",
        ),
        (r"\bmobile app\b|\bmobile application\b", "Mobile Application"),
        (r"\bweb application\b|\bweb app\b", "Web Application"),
        (r"\bwebsite\b", "Website"),
        (r"\bplatform\b", "Digital Platform"),
    ]

    for pattern, project_type in checks:
        for sentence in extract_sentences(request):
            if re.search(pattern, sentence, re.IGNORECASE):
                return project_type, sentence

    return None, None


def extract_features(request):
    feature_patterns = {
         "Course Browsing": (
            r"\b(?:browse|explore|view) courses\b|"
            r"\bbrowse course catalog\b"
        ),
        "Study Materials Access": (
            r"\b(?:access|download|view|get) study materials\b|"
            r"\bstudy materials\b"
        ),
        "Product Search": r"\bproduct search\b|\bsearch products\b",
        "Payment Integration": (
            r"\bpayment integration\b|"
            r"\bintegrate payments?\b|"
            r"\bpayment\s+(?:is\s+)?required\b"
        ),
        "Shopping Cart": r"\bshopping cart\b|\badd to cart\b",
        "Order Tracking": r"\border tracking\b|\btrack orders?\b",
        "Responsive Design": (
            r"\bresponsive design\b|"
            r"\bmust be responsive\b|"
            r"\bshould be responsive\b|"
            r"\bresponsive\b"
        ),
        "User Login": (
            r"\blogin\s+(?:is\s+)?required\b|"
            r"\brequires?\s+login\b"
        ),
        "Admin Dashboard": (
            r"\badmin dashboard\b|"
            r"\badministrator dashboard\b"
        ),
    }

    sentences = extract_sentences(request)
    features = []
    sources = []

    for feature, pattern in feature_patterns.items():
        for sentence in sentences:
            if re.search(pattern, sentence, re.IGNORECASE):
                if feature == "Responsive Design" and re.search(
                    r"\b(?:not|never)\s+(?:be\s+)?responsive\b|"
                    r"\bresponsive\s+design\s+(?:is\s+)?not\s+(?:required|needed)\b",
                    sentence,
                    re.IGNORECASE,
                ):
                    continue

                features.append(feature)
                sources.append({
                    "feature": feature,
                    "source": sentence,
                })
                break

    return features, sources


def classify_request(request):
    conflicts = detect_conflicts(request)
    conflict_statements = {
        statement
        for conflict in conflicts
        for statement in conflict["statements"]
    }

    confirmed = [
        phrase for phrase in extract_requirements(request)
        if phrase not in conflict_statements
    ]

    deadline_source = next(
        (
            sentence for sentence in extract_sentences(request)
            if _has_exact_deadline(sentence)
        ),
        None,
    )

    if (
        deadline_source
        and deadline_source not in conflict_statements
        and deadline_source not in confirmed
    ):
        confirmed.append(deadline_source)

    unclear = extract_vague_terms(request)
    missing = []

    project_type, project_type_source = extract_project_type(request)
    features, feature_sources = extract_features(request)

    conflicting_topics = {
        item["topic"] for item in conflicts
    }

    feature_topic_map = {
        "User Login": "Login",
        "Payment Integration": "Payment",
        "Responsive Design": "Responsive Design",
    }

    for feature, topic in feature_topic_map.items():
        if topic in conflicting_topics:
            features = [f for f in features if f != feature]
            feature_sources = [
                item for item in feature_sources
                if item["feature"] != feature
            ]

    needs_clarification = list(dict.fromkeys(
        item["topic"] for item in conflicts
    ))

    if not _has_budget(request) and "Budget" not in conflicting_topics:
        missing.append("Budget")

    if not re.search(
        r"\b(target audience|target users|target customers|"
        r"college students|students|customers|users)\b",
        request,
        re.IGNORECASE,
    ):
        missing.append("Target Audience")

    if not _has_exact_deadline(request) and "Deadline" not in conflicting_topics:
        missing.append("Deadline")

    is_website = bool(re.search(
        r"\b(website|web application|web app)\b",
        request,
        re.IGNORECASE,
    ))

    if is_website and not re.search(
        r"\b\d+\s+pages?\b", request, re.IGNORECASE
    ) and "Page Count" not in conflicting_topics:
        missing.append("Page Count")

    if not re.search(
        r"\b(python|django|flask|react|angular|wordpress|streamlit)\b",
        request, re.IGNORECASE,
    ) and "Technology" not in conflicting_topics:
        missing.append("Technology")

    login_mentioned = bool(re.search(
        r"\b(login\s+(?:is\s+)?(?:not\s+)?required|"
        r"no\s+login|requires?\s+login)\b",
        request,
        re.IGNORECASE,
    ))

    if not login_mentioned and "Login" not in conflicting_topics:
        missing.append("Login Requirement")

    if not project_type:
        missing.append("Project Type")

    return {
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "needs_clarification": needs_clarification,
        "project_type": project_type,
        "project_type_source": project_type_source,
        "features": features,
        "feature_sources": feature_sources,
        "conflicts": conflicts,
    }

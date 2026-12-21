import re
from .extractor import extract_sentences


def _unique(items):
    return list(dict.fromkeys(items))


def _value_conflict(sentences, topic, pattern, normalizer=None):
    found = []
    for sentence in sentences:
        match = re.search(pattern, sentence, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            normalized = normalizer(value) if normalizer else value.lower()
            found.append((normalized, sentence))

    values = {}
    for normalized, sentence in found:
        values.setdefault(normalized, []).append(sentence)

    if len(values) > 1:
        return {
            "topic": topic,
            "statements": _unique(
                sentence for _, sentence in found
            ),
            "status": "Needs client clarification",
        }
    return None


def detect_conflicts(request):
    sentences = extract_sentences(request)
    conflicts = []

    rules = [
        (
            "Login",
            r"\blogin\s+(?:is\s+)?required\b|"
            r"\brequires?\s+login\b|"
            r"\b(?:should|must|can)\s+be\s+able\s+to\s+log\s+in\b",
            r"\blogin\s+(?:functionality\s+)?(?:is\s+)?not\s+required\b|"
            r"\blogin\s+not\s+required\b|"
            r"\bno\s+login\b|"
            r"\blogin\s+is\s+not\s+needed\b",
        ),
        (
            "Payment",
            r"\bpayment\s+(?:is\s+)?required\b|"
            r"\bpayment integration\b|"
            r"\bintegrate payments?\b",
            r"\bpayment\s+(?:is\s+)?not\s+required\b|"
            r"\bno payment\b|"
            r"\bpayment integration\s+not required\b",
        ),
        (
            "Responsive Design",
            r"\bresponsive design\s+(?:is\s+)?required\b|"
            r"\bmust be responsive\b|"
            r"\bshould be responsive\b",
            r"\bnot responsive\b|"
            r"\bresponsive design\s+not required\b|"
            r"\bshould not be responsive\b",
        ),
    ]

    for topic, positive_pattern, negative_pattern in rules:
        positive = [
            s for s in sentences
            if re.search(positive_pattern, s, re.IGNORECASE)
        ]
        negative = [
            s for s in sentences
            if re.search(negative_pattern, s, re.IGNORECASE)
        ]
        if positive and negative:
            conflicts.append({
                "topic": topic,
                "statements": _unique(positive + negative),
                "status": "Needs client clarification",
            })

    # Different explicitly stated budgets
    budget_pattern = (
        r"\b(?:budget|cost|price)\s*(?:is|:|of|=)?\s*"
        r"(₹|rs\.?\s*|\$)\s*([\d,]+(?:\.\d+)?)"
    )
    budget_values = []
    for sentence in sentences:
        match = re.search(budget_pattern, sentence, re.IGNORECASE)
        if match:
            currency = match.group(1).lower().replace(" ", "")
            amount = match.group(2).replace(",", "")
            budget_values.append((currency + amount, sentence))
    if len({v for v, _ in budget_values}) > 1:
        conflicts.append({
            "topic": "Budget",
            "statements": _unique(s for _, s in budget_values),
            "status": "Needs client clarification",
        })

    # Different explicitly stated deadlines
    date = (
        r"(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
        r"|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
        r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|"
        r"sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"(?:\s+\d{4})?)"
    )
    deadline_values = []
    for sentence in sentences:
        if re.search(r"\b(deadline|due date|delivery date)\b", sentence, re.I):
            match = re.search(date, sentence, re.I)
            if match:
                deadline_values.append((match.group(0).lower(), sentence))
    if len({v for v, _ in deadline_values}) > 1:
        conflicts.append({
            "topic": "Deadline",
            "statements": _unique(s for _, s in deadline_values),
            "status": "Needs client clarification",
        })

    # Different page counts
    page_values = []
    for sentence in sentences:
        match = re.search(r"\b(\d+)\s+pages?\b", sentence, re.I)
        if match:
            page_values.append((match.group(1), sentence))
    if len({v for v, _ in page_values}) > 1:
        conflicts.append({
            "topic": "Page Count",
            "statements": _unique(s for _, s in page_values),
            "status": "Needs client clarification",
        })

    # Different explicit technology choices
    tech_pattern = (
        r"\b(?:use|using|built with|build with|develop with|"
        r"technology is|tech stack is)\s+"
        r"(python|django|flask|react|angular|wordpress|streamlit)\b"
    )
    tech_values = []
    for sentence in sentences:
        match = re.search(tech_pattern, sentence, re.I)
        if match:
            tech_values.append((match.group(1).lower(), sentence))
    if len({v for v, _ in tech_values}) > 1:
        conflicts.append({
            "topic": "Technology",
            "statements": _unique(s for _, s in tech_values),
            "status": "Needs client clarification",
        })

    return conflicts

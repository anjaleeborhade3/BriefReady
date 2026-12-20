import re
from .extractor import extract_sentences


def detect_conflicts(request):
    sentences = extract_sentences(request)
    conflicts = []

    rules = [
        (
            "Login",
            r"\blogin\s+(?:is\s+)?required\b|\brequires?\s+login\b",
            r"\blogin\s+is\s+not\s+required\b|"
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
            sentence for sentence in sentences
            if re.search(positive_pattern, sentence, re.IGNORECASE)
        ]

        negative = [
            sentence for sentence in sentences
            if re.search(negative_pattern, sentence, re.IGNORECASE)
        ]

        if positive and negative:
            conflicts.append({
                "topic": topic,
                "statements": list(dict.fromkeys(positive + negative)),
                "status": "Needs client clarification",
            })

    return conflicts

import re
from .extractor import extract_sentences


def detect_conflicts(request):
    sentences = extract_sentences(request)
    conflicts = []

    login_positive = re.compile(
        r"\blogin\s+(?:is\s+)?required\b|\brequires?\s+login\b",
        re.IGNORECASE
    )

    login_negative = re.compile(
        r"\blogin\s+is\s+not\s+required\b|"
        r"\blogin\s+not\s+required\b|"
        r"\bno\s+login\b|"
        r"\blogin\s+is\s+not\s+needed\b",
        re.IGNORECASE
    )

    positive = [s for s in sentences if login_positive.search(s)]
    negative = [s for s in sentences if login_negative.search(s)]

    if positive and negative:
        conflicts.append({
            "topic": "Login",
            "statements": positive + negative,
            "status": "Needs client clarification"
        })

    payment_yes = [
        s for s in sentences
        if re.search(r"\bpayment\s+(?:is\s+)?required\b", s, re.IGNORECASE)
    ]

    payment_no = [
        s for s in sentences
        if re.search(
            r"\bpayment\s+(?:is\s+)?not\s+required\b|\bno payment\b",
            s,
            re.IGNORECASE
        )
    ]

    if payment_yes and payment_no:
        conflicts.append({
            "topic": "Payment",
            "statements": payment_yes + payment_no,
            "status": "Needs client clarification"
        })

    responsive_yes = [
        s for s in sentences
        if re.search(
            r"\bresponsive design\s+(?:is\s+)?required\b|"
            r"\bmust be responsive\b",
            s,
            re.IGNORECASE
        )
    ]

    responsive_no = [
        s for s in sentences
        if re.search(
            r"\bnot responsive\b|"
            r"\bresponsive design\s+not required\b",
            s,
            re.IGNORECASE
        )
    ]

    if responsive_yes and responsive_no:
        conflicts.append({
            "topic": "Responsive Design",
            "statements": responsive_yes + responsive_no,
            "status": "Needs client clarification"
        })

    return conflicts

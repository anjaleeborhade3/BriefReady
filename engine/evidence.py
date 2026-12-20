def build_evidence(classification):
    evidence = []

    for phrase in classification.get("confirmed", []):
        evidence.append({
            "status": "Confirmed",
            "source": phrase,
            "detail": "Explicitly stated in the request",
        })

    for phrase in classification.get("unclear", []):
        evidence.append({
            "status": "Unclear",
            "source": phrase,
            "detail": "Needs clarification",
        })

    for field in classification.get("missing", []):
        evidence.append({
            "status": "Missing",
            "source": None,
            "detail": "Information not provided",
            "field": field,
        })

    return evidence

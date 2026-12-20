def build_evidence(classification, conflicts=None):
    evidence = []

    conflict_statements = {
        statement
        for conflict in (conflicts or [])
        for statement in conflict.get("statements", [])
    }

    for phrase in classification.get("confirmed", []):
        evidence.append({
            "status": "Confirmed",
            "source": phrase,
            "detail": "Explicitly stated in the request.",
        })

    for conflict in conflicts or []:
        for statement in conflict.get("statements", []):
            evidence.append({
                "status": "Conflict",
                "field": conflict["topic"],
                "source": statement,
                "detail": "Conflicting requirement. Client clarification is required.",
            })

    project_type = classification.get("project_type")
    project_source = classification.get("project_type_source")

    if project_type and project_source:
        evidence.append({
            "status": "Structured",
            "field": "Project Type",
            "value": project_type,
            "source": project_source,
            "detail": "Project type identified from the request.",
        })

    for item in classification.get("feature_sources", []):
        evidence.append({
            "status": "Structured",
            "field": "Feature",
            "value": item["feature"],
            "source": item["source"],
            "detail": "Feature identified from the request.",
        })

    for phrase in classification.get("unclear", []):
        evidence.append({
            "status": "Unclear",
            "source": phrase,
            "detail": "Needs clarification.",
        })

    for field in classification.get("missing", []):
        evidence.append({
            "status": "Missing",
            "source": None,
            "detail": "Information not provided.",
            "field": field,
        })

    return evidence

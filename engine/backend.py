from .classifier import classify_request
from .evidence import build_evidence
from .questions import (generate_questions, generate_prioritized_questions)
from .deliverables import generate_deliverables
from .brief import build_project_brief


def analyze_request(request):
    if not isinstance(request, str):
        raise ValueError("Request must be text.")

    if not request.strip():
        raise ValueError("Please enter a project request.")

    classification = classify_request(request)
    conflicts = classification["conflicts"]

    deliverables = generate_deliverables(
        classification["project_type"],
        classification["features"],
        request,
    )

    result = {
        "original_request": request,
        "confirmed": classification["confirmed"],
        "unclear": classification["unclear"],
        "missing": classification["missing"],
        "needs_clarification": classification["needs_clarification"],
        "project_type": classification["project_type"],
        "features": classification["features"],
        "evidence": build_evidence(classification, conflicts),
        "conflicts": conflicts,
        "questions": generate_questions(classification, conflicts),
        "prioritized_questions": generate_prioritized_questions(
            classification, conflicts
        ),
        "deliverables": [
            {"name": item, "completed": False}
            for item in deliverables
        ],
    }

    result["project_brief"] = build_project_brief(
        result, request
    )

    return result


def apply_conflict_resolutions(result, resolutions):
    """Apply explicit user choices without mutating the original analysis."""
    import copy
    import re

    updated = copy.deepcopy(result)
    resolutions = resolutions if isinstance(resolutions, dict) else {}
    brief = updated.setdefault("project_brief", {})
    features = list(updated.get("features", []))
    unresolved = []

    negative_patterns = {
        "Login": r"\b(?:not\s+(?:required|needed|necessary)|no\s+login|without\s+login|login\s+(?:is\s+)?not\s+(?:required|needed)|authentication\s+not\s+required)\b",
        "Payment": r"\b(?:not\s+(?:required|needed|necessary)|no\s+payment|without\s+payment|payment\s+(?:is\s+)?not\s+(?:required|needed))\b",
        "Responsive Design": r"\b(?:not\s+responsive|not\s+(?:required|needed|necessary)|should\s+not\s+be\s+responsive|must\s+not\s+be\s+responsive)\b",
    }

    for conflict in updated.get("conflicts", []):
        topic = conflict.get("topic")
        selected = resolutions.get(topic)

        if selected not in conflict.get("statements", []):
            conflict["status"] = "Needs client clarification"
            conflict["resolution"] = None
            unresolved.append(topic)
            continue

        conflict["status"] = "Resolved"
        conflict["resolution"] = selected

        negative = bool(
            topic in negative_patterns
            and re.search(negative_patterns[topic], selected, re.IGNORECASE)
        )

        feature_by_topic = {
            "Login": "User Login",
            "Payment": "Payment Integration",
            "Responsive Design": "Responsive Design",
        }
        feature = feature_by_topic.get(topic)

        if feature:
            if negative:
                features = [item for item in features if item != feature]
            elif feature not in features:
                features.append(feature)

        if topic == "Login":
            brief["login_requirement"] = "Not required" if negative else "Required"

        elif topic == "Budget":
            match = re.search(
                r"(?:₹|rs\.?\s*|\$)\s*[\d,]+(?:\.\d+)?",
                selected,
                re.IGNORECASE,
            )
            if match:
                brief["budget"] = match.group(0)

        elif topic == "Deadline":
            match = re.search(
                r"\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
                r"|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|"
                r"mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
                r"jul(?:y)?|aug(?:ust)?|sep(?:tember)?|"
                r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
                r"(?:\s+\d{4})?",
                selected,
                re.IGNORECASE,
            )
            if match:
                brief["deadline"] = match.group(0)

        elif topic == "Page Count":
            match = re.search(r"\b\d+\s+pages?\b", selected, re.IGNORECASE)
            if match:
                brief["page_count"] = match.group(0)

        elif topic == "Technology":
            match = re.search(
                r"\b(python|django|flask|react|angular|wordpress|streamlit)\b",
                selected,
                re.IGNORECASE,
            )
            if match:
                brief["technology"] = match.group(0)

        # A user choice is traceable, but is not represented as client-confirmed.
        updated.setdefault("evidence", []).append({
            "status": "User-selected decision",
            "field": topic,
            "value": selected,
            "source": selected,
            "detail": "Selected in the application by the user; client confirmation is not independently verified.",
        })

    updated["features"] = features
    brief["features"] = ", ".join(features)
    updated["needs_clarification"] = unresolved
    brief["needs_clarification"] = ", ".join(unresolved)

    # Regenerate deliverables from the resolved feature list.
    # Passing an empty request prevents the original contradictory wording
    # from overriding the user's explicit selection.
    previous_status = {
        item.get("name"): bool(item.get("completed", False))
        for item in updated.get("deliverables", [])
    }
    regenerated = generate_deliverables(
        updated.get("project_type"),
        features,
        request="",
    )
    updated["deliverables"] = [
        {
            "name": item,
            "completed": previous_status.get(item, False),
        }
        for item in regenerated
    ]

    unresolved_conflicts = [
        conflict
        for conflict in updated.get("conflicts", [])
        if conflict.get("status") != "Resolved"
    ]

    classification = {
        "missing": updated.get("missing", []),
        "unclear": updated.get("unclear", []),
    }

    updated["prioritized_questions"] = generate_prioritized_questions(
        classification, unresolved_conflicts
    )
    updated["questions"] = [
        item["question"] for item in updated["prioritized_questions"]
    ]

    updated["project_brief"] = brief
    return updated

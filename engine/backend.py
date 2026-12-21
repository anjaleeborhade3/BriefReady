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

from .classifier import classify_request
from .conflicts import detect_conflicts
from .evidence import build_evidence
from .questions import generate_questions


def analyze_request(request):
    if not isinstance(request, str):
        raise ValueError("Request must be text.")

    if not request.strip():
        raise ValueError("Please enter a project request.")

    classification = classify_request(request)
    conflicts = detect_conflicts(request)

    return {
        "original_request": request,
        "confirmed": classification["confirmed"],
        "unclear": classification["unclear"],
        "missing": classification["missing"],
        "evidence": build_evidence(classification),
        "conflicts": conflicts,
        "questions": generate_questions(classification, conflicts),
    }

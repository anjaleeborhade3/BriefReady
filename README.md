# BriefReady

**Turn vague project requests into structured project briefs.**

BriefReady is a Python-based, rule-driven project requirement analysis tool. It analyses client requests, identifies confirmed, unclear and missing information, detects supported requirement conflicts and generates clarification questions.

## Features

- Project type identification.
- Requirement and feature detection.
- Confirmed, unclear and genuinely missing information classification.
- Separate Needs Client Clarification status for conflicting fields.
- Conflict detection for:
  - Login requirements.
  - Payment requirements.
  - Responsive design.
  - Different budget values.
  - Different deadlines.
  - Different page counts.
  - Different technology choices.
- Conflict-aware evidence traceability.
- Prioritized client clarification questions.
- Duplicate clarification question reduction.
- Project-specific suggested deliverables checklist.
- Editable structured project brief.
- JSON analysis export.
- Markdown project brief export.
- Streamlit interactive interface.

## Technology Stack

- Python
- Streamlit
- Regular Expressions (Regex)
- Pytest

## Installation

    git clone https://github.com/anjaleeborhade3/BriefReady.git
    cd BriefReady
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

## Run

    python -m streamlit run app.py

## Run Tests

    python -m pytest -v tests/

## Project Structure

    BriefReady/
    ├── app.py
    ├── engine/
    │   ├── backend.py
    │   ├── brief.py
    │   ├── classifier.py
    │   ├── conflicts.py
    │   ├── deliverables.py
    │   ├── evidence.py
    │   ├── exports.py
    │   ├── extractor.py
    │   └── questions.py
    ├── tests/
    │   ├── test_backend.py
    │   ├── test_edge_cases.py
    │   ├── test_round2_improvements.py
    │   ├── test_classification_status.py
    │   └── test_quality_improvements.py
    ├── backups/
    ├── requirements.txt
    └── README.md

## How It Works

1. Accepts a client's project request.
2. Extracts relevant statements and identifies the project type.
3. Classifies information as confirmed, unclear or genuinely missing.
4. Separately identifies fields that need client clarification.
5. Detects supported contradictory requirements.
6. Excludes conflicting statements from confirmed requirements.
7. Preserves evidence to support requirement classification.
8. Generates prioritized client clarification questions.
9. Creates an editable project brief and suggested deliverables checklist.
10. Exports analysis as JSON and the project brief as Markdown.

## Limitations

- Uses predefined rules and regular expressions, not an integrated LLM.
- Detects only supported project types, features and conflict patterns.
- Complex natural-language statements may require manual review.
- Generated deliverables are suggestions, not client-confirmed scope.
- Client clarification is required to resolve detected conflicts and missing decisions.

## Author

**Anjali Borhade**

GitHub: https://github.com/anjaleeborhade3

---

**BriefReady | Rule-based project brief analysis**

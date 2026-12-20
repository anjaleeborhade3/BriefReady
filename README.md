# BriefReady

**Turn vague project requests into structured project briefs.**

BriefReady is a Python-based, rule-driven project requirement analysis tool. It analyses client requests, identifies confirmed, unclear and missing information, detects supported requirement conflicts and generates clarification questions.

## Features

- Project type identification.
- Requirement and feature detection.
- Confirmed, unclear and missing information classification.
- Conflict detection for:
  - Login requirements.
  - Payment requirements.
  - Responsive design.
  - Different budget values.
  - Different deadlines.
  - Different page counts.
  - Different technology choices.
- Conflict-aware evidence traceability.
- Client clarification questions.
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
    │   └── test_round2_improvements.py
    ├── backups/
    ├── requirements.txt
    └── README.md

## How It Works

1. Accepts a client's project request.
2. Extracts relevant statements and identifies the project type.
3. Classifies information as confirmed, unclear or missing.
4. Detects supported contradictory requirements.
5. Excludes conflicting statements from confirmed requirements.
6. Preserves evidence to support requirement classification.
7. Generates client clarification questions.
8. Creates an editable project brief and suggested deliverables checklist.
9. Exports analysis as JSON and the brief as Markdown.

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

# BriefReady

**Turn vague project requests into structured project briefs.**

BriefReady is a Python-based, rule-driven project requirement analysis tool. It analyses client requests, identifies confirmed, unclear and missing information, detects supported requirement conflicts and generates clarification questions.

## Features

- Project type identification and requirement/feature detection.
- Classification of confirmed, unclear and genuinely missing information.
- Conflict detection for login, payment, responsive design, budget, deadlines, page counts and technology choices.
- Separate client-clarification status for conflicting fields.
- Conflict-aware evidence traceability.
- Prioritized clarification questions with duplicate reduction.
- Project-specific suggested deliverables checklist.
- Editable structured project brief.
- Reusable project templates.
- PDF project report generation.
- JSON analysis export.
- Markdown project brief export and preview.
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

    python -m pytest -q tests/

## Project Structure

    BriefReady/
    ├── app.py
    ├── engine/
    │   ├── __init__.py
    │   ├── backend.py
    │   ├── backend.py.round3-conflict-backup
    │   ├── brief.py
    │   ├── brief.py.round3-backup
    │   ├── classifier.py
    │   ├── classifier.py.pre-guidance-fix-backup
    │   ├── classifier.py.round3-backup
    │   ├── classifier.py.step1b-backup
    │   ├── classifier.py.template-login-fix-backup
    │   ├── conflicts.py
    │   ├── conflicts.py.round3-conflict-backup
    │   ├── deliverables.py
    │   ├── evidence.py
    │   ├── exports.py
    │   ├── extractor.py
    │   ├── extractor.py.round3-backup
    │   ├── pdf_export.py
    │   ├── questions.py
    │   ├── state.py
    │   ├── templates.py
    │   ├── templates.py.pre-guidance-fix-backup
    │   ├── templates.py.template-login-fix-backup
    ├── tests/
    │   ├── test_advanced_understanding.py
    │   ├── test_advanced_understanding.py.template-login-fix-backup
    │   ├── test_backend.py
    │   ├── test_brief_clarification_features.py
    │   ├── test_classification_status.py
    │   ├── test_conflict_resolution.py
    │   ├── test_edge_cases.py
    │   ├── test_pdf_export.py
    │   ├── test_quality_improvements.py
    │   ├── test_round2_improvements.py
    │   ├── test_state_sync.py
    │   ├── test_templates.py
    ├── screenshots/
    │   ├── 01_main_interface.png
    │   ├── 02_project_brief.png
    │   ├── 03_markdown_preview.png
    │   ├── 04_deliverables.png
    │   ├── 05_editable_brief.png
    │   ├── 06_clarification_questions.png
    │   ├── 07_evidence_traceability.png
    │   ├── 08_conflict_detection.png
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
10. Generates PDF, JSON and Markdown outputs.

## Limitations

- Uses predefined rules and regular expressions, not an integrated LLM.
- Detects only supported project types, features and conflict patterns.
- Complex natural-language statements may require manual review.
- Generated deliverables are suggestions, not client-confirmed scope.
- Client clarification is required to resolve detected conflicts and missing decisions.

## Verification

The project test suite was verified with **128 passing tests** during the final audit on 27 December 2026. Compilation and Streamlit startup checks also passed during that audit.

## Author

**Anjali Borhade**

GitHub: https://github.com/anjaleeborhade3

---

**BriefReady | Rule-based project brief analysis**

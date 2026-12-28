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
- Project-specific suggested deliverables checklist with completion-status tracking.
- Editable structured project brief.
- User-controlled conflict-resolution workflow for detected requirement conflicts.
- Preservation of deliverables completion status across supported navigation and conflict-resolution interactions.
- Three reusable starter templates: Website, E-commerce Website and Mobile Application.
- PDF project report generation with deliverables completion status.
- JSON analysis export with deliverables completion status.
- Markdown project brief export and preview with completion-status information.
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
    ├── .devcontainer/
    │   └── devcontainer.json
    ├── app.py
    ├── engine/
    │   ├── __init__.py
    │   ├── backend.py
    │   ├── brief.py
    │   ├── classifier.py
    │   ├── conflicts.py
    │   ├── deliverables.py
    │   ├── evidence.py
    │   ├── exports.py
    │   ├── extractor.py
    │   ├── login.py
    │   ├── pdf_export.py
    │   ├── questions.py
    │   ├── state.py
    │   └── templates.py
    ├── tests/
    │   ├── test_advanced_understanding.py
    │   ├── test_backend.py
    │   ├── test_brief_clarification_features.py
    │   ├── test_classification_status.py
    │   ├── test_conflict_resolution.py
    │   ├── test_edge_cases.py
    │   ├── test_pdf_export.py
    │   ├── test_quality_improvements.py
    │   ├── test_round2_improvements.py
    │   ├── test_state_sync.py
    │   └── test_templates.py
    ├── screenshots/
    │   ├── 01_main_interface.png
    │   ├── 02_project_brief.png
    │   ├── 03_markdown_preview.png
    │   ├── 04_deliverables.png
    │   ├── 05_editable_brief.png
    │   ├── 06_clarification_questions.png
    │   ├── 07_evidence_traceability.png
    │   └── 08_conflict_detection.png
    ├── PHASE2_FINAL_CHECKLIST.md
    ├── generate_report.py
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
10. Allows users to review and resolve detected conflicts through a controlled resolution workflow.
11. Maintains deliverables completion status across supported navigation and conflict-resolution interactions.
12. Supports reusable starter templates for Website, E-commerce Website and Mobile Application projects.
13. Generates PDF, JSON and Markdown outputs while preserving deliverables completion-status information.

## Limitations

- Uses predefined rules and regular expressions, not an integrated LLM.
- Detects only supported project types, features and conflict patterns.
- Complex natural-language statements may require manual review.
- Generated deliverables are suggestions, not client-confirmed scope.
- Client clarification is required to resolve detected conflicts and missing decisions.

## Verification

The local test suite passed **134 tests** on 28 December 2026. The 27 active Python files compiled successfully and `git diff --check` passed. The public app was reachable and generated a sample brief. The deployed version still showed the Ask client navigation issue, which is covered by the local regression test.

## Application

Public app: https://briefready-anjali.streamlit.app/

## Round 3 report

After the approved commit and push, generate a new PDF with the verified test count. The generator refuses to overwrite existing files.

    python generate_report.py --output BriefReady_Round3_Final.pdf --test-count 134

Use the actual passing-test count if it changes. The report records local Git references at generation time.

## Author

**Anjali Borhade**

GitHub: https://github.com/anjaleeborhade3

---

**BriefReady | Rule-based project brief analysis**

# 📋 BriefReady

**Turn vague project requests into structured project briefs.**

BriefReady is a Python-based, rule-driven project requirement analysis tool. It identifies confirmed, unclear and missing information, detects supported requirement conflicts and generates clarification questions.

## Features

- Project type identification.
- Requirement and feature detection.
- Login, payment and responsive-design conflict detection.
- Conflict-aware evidence traceability.
- Client clarification questions.
- Project-specific deliverables checklist.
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

```bash
git clone https://github.com/anjaleeborhade3/BriefReady.git
cd BriefReady
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python -m streamlit run app.py
```

## Run Tests

```bash
python -m pytest -v tests/
```

## Project Structure

```text
BriefReady/
├── app.py
├── engine/
│   ├── backend.py
│   ├── brief.py
│   ├── classifier.py
│   ├── conflicts.py
│   ├── deliverables.py
│   ├── evidence.py
│   ├── extractor.py
│   └── questions.py
├── tests/
├── backups/
├── requirements.txt
└── README.md
```

## How It Works

1. Extracts relevant statements from a client request.
2. Identifies project type and supported features.
3. Classifies confirmed, unclear and missing information.
4. Detects supported contradictory requirements.
5. Excludes conflicting statements from confirmed requirements.
6. Generates evidence and clarification questions.
7. Creates an editable project brief and deliverables checklist.
8. Exports analysis as JSON and the brief as Markdown.

## Limitations

- Uses predefined rules and regular expressions, not an integrated LLM.
- Detects only supported project types, features and conflict patterns.
- Complex natural-language statements may require manual review.
- Generated deliverables are suggested checklist items, not a verified project scope.

## Author

**Anjali Borhade**

GitHub: https://github.com/anjaleeborhade3

---

**BriefReady | Rule-based project brief analysis**

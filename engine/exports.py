import json

from .brief import render_markdown_brief


def build_json_export(result):
    if not isinstance(result, dict):
        raise ValueError("Export data must be a dictionary.")

    return json.dumps(
        result,
        indent=2,
        ensure_ascii=False,
        allow_nan=False,
    )


def build_markdown_export(result):
    if not isinstance(result, dict):
        raise ValueError("Export data must be a dictionary.")

    brief = result.get("project_brief")
    deliverables = result.get("deliverables")

    if not isinstance(brief, dict):
        raise ValueError("Project brief is missing or invalid.")

    if not isinstance(deliverables, list):
        raise ValueError("Deliverables are missing or invalid.")

    return render_markdown_brief(brief, deliverables)

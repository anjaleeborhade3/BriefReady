import json

from .brief import render_markdown_brief


def build_json_export(result):
    return json.dumps(result, indent=2, ensure_ascii=False)


def build_markdown_export(result):
    return render_markdown_brief(
        result["project_brief"],
        result["deliverables"],
    )

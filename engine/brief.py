import re


def build_project_brief(classification, original_request):
    text = original_request

    budget_match = re.search(
        r"(?:₹|rs\.?\s*)\s*\d[\d,]*(?:\.\d+)?|\$\s*\d[\d,]*(?:\.\d+)?",
        text,
        re.IGNORECASE
    )

    page_match = re.search(
        r"\b\d+\s+pages?\b", text, re.IGNORECASE
    )

    technology_match = re.search(
        r"\b(python|django|flask|react|angular|wordpress|streamlit)\b",
        text,
        re.IGNORECASE
    )

    audience_match = re.search(
        r"\b(?:for|targeting)\s+(?:college\s+)?"
        r"(?:students|customers|users|children|businesses)\b",
        text,
        re.IGNORECASE
    )

    deadline_match = re.search(
        r"\bby\s+\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b|"
        r"\bby\s+\d{1,2}\s+[A-Za-z]+\s*\d{0,4}",
        text,
        re.IGNORECASE
    )

    login_conflict = any(
        item.get("topic") == "Login"
        for item in classification.get("conflicts", [])
    )

    login_not_required = bool(re.search(
        r"\b(?:login|log in)\s+(?:is\s+)?not\s+required\b|"
        r"\bno\s+login(?:\s+is)?\s+(?:required|needed)\b|"
        r"\b(?:do|does)\s+not\s+require\s+login\b",
        text,
        re.IGNORECASE,
    ))

    if login_conflict:
        login = "Needs clarification"
    elif login_not_required:
        login = "Not required"
    elif "User Login" in classification.get("features", []):
        login = "Required"
    else:
        login = "Not specified"

    return {
        "project_type": classification.get("project_type") or "",
        "project_overview": text,
        "budget": budget_match.group(0) if budget_match else "",
        "target_audience": audience_match.group(0) if audience_match else "",
        "deadline": deadline_match.group(0) if deadline_match else "",
        "page_count": page_match.group(0) if page_match else "",
        "technology": technology_match.group(0) if technology_match else "",
        "login_requirement": login,
        "features": ", ".join(classification.get("features", [])),
    }


def render_markdown_brief(brief, deliverables):
    lines = [
        "# Project Brief",
        "",
        "## Project Overview",
        brief.get("project_overview", ""),
        "",
        "## Project Details",
    ]

    fields = [
        ("Project Type", "project_type"),
        ("Budget", "budget"),
        ("Target Audience", "target_audience"),
        ("Deadline", "deadline"),
        ("Page Count", "page_count"),
        ("Technology", "technology"),
        ("Login Requirement", "login_requirement"),
        ("Features", "features"),
    ]

    for label, key in fields:
        value = brief.get(key, "")
        lines.append(f"- **{label}:** {value or 'Not specified'}")

    lines.extend(["", "## Deliverables"])

    for item in deliverables:
        status = "x" if item.get("completed") else " "
        lines.append(f"- [{status}] {item['name']}")

    return "\n".join(lines)

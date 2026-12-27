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
        r"\b(?:for|targeting|target\s+audience\s+is)\s+"
        r"(?P<audience>(?:college\s+|school\s+)?"
        r"(?:students|customers|users|children|businesses|"
        r"teachers|employees|developers|beginners))\b",
        text,
        re.IGNORECASE
    )

    date_pattern = (
        r"(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
        r"|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|"
        r"apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|"
        r"sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
        r"(?:\s+\d{4})?)"
    )
    deadline_match = re.search(
        rf"\b(?:deadline|due date|delivery date)\s*"
        rf"(?:(?:is|:|-)\s*)?(?:by\s+)?"
        rf"(?P<date>{date_pattern})\b|"
        rf"\bby\s+(?P<by_date>{date_pattern})\b",
        text,
        re.IGNORECASE
    )

    conflicts = {
        item.get("topic")
        for item in classification.get("conflicts", [])
    }

    login_conflict = any(
        item.get("topic") == "Login"
        for item in classification.get("conflicts", [])
    )

    login_not_required = bool(re.search(
        r"\b(?:cannot|can't|can not|unable to|not able to)\s+"
        r"(?:log[ -]?in|sign[ -]?in|login)\b|"
        r"\b(?:login|log[ -]?in|sign[ -]?in|authentication)\s+"
        r"(?:is\s+)?not\s+(?:required|needed)\b|"
        r"\bno\s+(?:login|sign[ -]?in|authentication)\b|"
        r"\b(?:do|does)\s+not\s+require\s+"
        r"(?:login|sign[ -]?in|authentication)\b|"
        r"\bwithout\s+(?:login|sign[ -]?in)\b",
        text,
        re.IGNORECASE,
    ))

    login_required = (
        "User Login" in classification.get("features", [])
        or bool(re.search(
            r"\b(?:sign[ -]?in|log[ -]?in|authentication)\b",
            text,
            re.IGNORECASE,
        ))
    )

    if login_conflict:
        login = "Needs clarification"
    elif login_not_required:
        login = "Not required"
    elif login_required:
        login = "Required"
    else:
        login = "Not specified"

    return {
        "project_type": classification.get("project_type") or "",
        "project_overview": text,
        "budget": "Needs clarification" if "Budget" in conflicts else (budget_match.group(0) if budget_match else ""),
        "target_audience": (
            audience_match.group("audience").title()
            if audience_match else ""
        ),
        "deadline": (
            "Needs clarification" if "Deadline" in conflicts
            else (
                deadline_match.group("date") or deadline_match.group("by_date")
                if deadline_match else ""
            )
        ),
        "page_count": "Needs clarification" if "Page Count" in conflicts else (page_match.group(0) if page_match else ""),
        "technology": "Needs clarification" if "Technology" in conflicts else (technology_match.group(0) if technology_match else ""),
        "login_requirement": login,
        "features": ", ".join(classification.get("features", [])),
        "needs_clarification": ", ".join(
            classification.get("needs_clarification", [])
        ),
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

    clarification = brief.get("needs_clarification", "")
    if clarification:
        lines.extend([
            "",
            "## Needs Client Clarification",
            *[f"- {item.strip()}" for item in clarification.split(",") if item.strip()],
        ])

    lines.extend(["", "## Deliverables"])

    for item in deliverables:
        status = "x" if item.get("completed") else " "
        lines.append(f"- [{status}] {item['name']}")

    return "\n".join(lines)

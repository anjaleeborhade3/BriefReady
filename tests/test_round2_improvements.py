from engine.backend import analyze_request
from engine.exports import build_json_export, build_markdown_export
import json


def test_different_budgets_are_conflict():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )
    assert any(c["topic"] == "Budget" for c in result["conflicts"])
    assert "Budget" in result["needs_clarification"]


def test_different_deadlines_are_conflict():
    result = analyze_request(
        "Build a website. Deadline is 25 December 2026. "
        "Deadline is 30 December 2026."
    )
    assert any(c["topic"] == "Deadline" for c in result["conflicts"])
    assert "Deadline" in result["needs_clarification"]


def test_different_page_counts_are_conflict():
    result = analyze_request(
        "Build a website. It should have 5 pages. It should have 8 pages."
    )
    assert any(c["topic"] == "Page Count" for c in result["conflicts"])
    assert "Page Count" in result["needs_clarification"]


def test_different_technology_choices_are_conflict():
    result = analyze_request(
        "Build a website. Use Python. Use React."
    )
    assert any(c["topic"] == "Technology" for c in result["conflicts"])
    assert "Technology" in result["needs_clarification"]


def test_same_budget_repeated_is_not_conflict():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. The budget is ₹20,000."
    )
    assert not any(c["topic"] == "Budget" for c in result["conflicts"])


def test_same_page_count_repeated_is_not_conflict():
    result = analyze_request(
        "Build a website. It should have 5 pages. It needs 5 pages."
    )
    assert not any(c["topic"] == "Page Count" for c in result["conflicts"])


def test_conflict_statements_are_not_confirmed():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )
    assert not any(
        "Budget is ₹20,000" in item or "Budget is ₹30,000" in item
        for item in result["confirmed"]
    )


def test_json_export_is_valid_and_contains_original_request():
    result = analyze_request("Build a website for students.")
    exported = build_json_export(result)
    parsed = json.loads(exported)
    assert parsed["original_request"] == "Build a website for students."


def test_markdown_export_contains_brief_and_deliverables():
    result = analyze_request("Build a website for students.")
    exported = build_markdown_export(result)
    assert "# Project Brief" in exported
    assert "## Deliverables" in exported


def test_suggested_deliverables_have_completion_state():
    result = analyze_request("Build a website.")
    assert result["deliverables"]
    assert all(
        isinstance(item["completed"], bool)
        for item in result["deliverables"]
    )

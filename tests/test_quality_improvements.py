import json
import pytest

from engine.backend import analyze_request
from engine.exports import build_json_export, build_markdown_export
from engine.questions import generate_prioritized_questions


def test_conflict_question_has_high_priority():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    items = result["prioritized_questions"]
    budget_questions = [
        item for item in items if item["topic"] == "Budget"
    ]

    assert len(budget_questions) == 1
    assert budget_questions[0]["priority"] == "High"


def test_conflict_does_not_create_duplicate_generic_question():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    budget_questions = [
        item for item in result["prioritized_questions"]
        if item["topic"] == "Budget"
    ]

    assert len(budget_questions) == 1


def test_vague_questions_are_deduplicated():
    classification = {
        "missing": [],
        "unclear": ["asap", "as soon as possible"],
    }

    items = generate_prioritized_questions(classification)

    assert len(items) == 1


def test_questions_have_valid_priority_values():
    result = analyze_request(
        "Build a modern website for students."
    )

    assert result["prioritized_questions"]
    assert all(
        item["priority"] in {"High", "Medium", "Low"}
        for item in result["prioritized_questions"]
    )


def test_high_priority_questions_come_before_medium():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. "
        "The design should be modern."
    )

    priorities = [
        item["priority"] for item in result["prioritized_questions"]
    ]

    order = {"High": 0, "Medium": 1, "Low": 2}
    assert priorities == sorted(priorities, key=order.get)


def test_same_budget_is_not_a_false_positive_conflict():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. "
        "The budget is ₹20,000."
    )

    assert not any(
        item["topic"] == "Budget"
        for item in result["conflicts"]
    )


def test_same_page_count_is_not_a_false_positive_conflict():
    result = analyze_request(
        "Build a website. It should have 5 pages. "
        "It needs 5 pages."
    )

    assert not any(
        item["topic"] == "Page Count"
        for item in result["conflicts"]
    )


def test_negative_login_statement_is_not_login_feature():
    result = analyze_request(
        "Build a website. Login is not required."
    )

    assert "User Login" not in result["features"]
    assert not result["conflicts"]


def test_different_budgets_are_not_missed():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    assert any(
        item["topic"] == "Budget"
        for item in result["conflicts"]
    )


def test_different_technologies_are_not_missed():
    result = analyze_request(
        "Build a website. Use Python. Use React."
    )

    assert any(
        item["topic"] == "Technology"
        for item in result["conflicts"]
    )


def test_login_contradiction_is_not_missed():
    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )

    assert any(
        item["topic"] == "Login"
        for item in result["conflicts"]
    )


def test_json_export_round_trip_preserves_result():
    result = analyze_request("Build a website for students.")

    exported = build_json_export(result)
    parsed = json.loads(exported)

    assert parsed == result
    assert parsed["original_request"] == result["original_request"]


def test_json_export_rejects_invalid_input():
    with pytest.raises(ValueError):
        build_json_export(None)


def test_markdown_export_contains_project_details():
    result = analyze_request(
        "Build a website for students. Budget is ₹20,000."
    )

    exported = build_markdown_export(result)

    assert "# Project Brief" in exported
    assert "## Project Details" in exported
    assert "Budget" in exported
    assert "Students" in exported


def test_markdown_export_contains_deliverable_checkboxes():
    result = analyze_request("Build a website.")

    exported = build_markdown_export(result)

    assert "## Deliverables" in exported
    assert "- [ ]" in exported


def test_markdown_export_rejects_invalid_brief():
    with pytest.raises(ValueError):
        build_markdown_export({
            "project_brief": None,
            "deliverables": [],
        })


def test_markdown_export_rejects_invalid_deliverables():
    result = analyze_request("Build a website.")
    result["deliverables"] = None

    with pytest.raises(ValueError):
        build_markdown_export(result)


def test_original_question_string_api_is_preserved():
    result = analyze_request("Build a website for students.")

    assert isinstance(result["questions"], list)
    assert all(
        isinstance(question, str)
        for question in result["questions"]
    )


def test_login_conflict_detects_natural_language_statements():
    result = analyze_request(
        "Build a website for college students. "
        "Students should be able to log in to their accounts. "
        "Login functionality is not required."
    )

    login_conflict = next(
        item for item in result["conflicts"]
        if item["topic"] == "Login"
    )

    assert len(login_conflict["statements"]) == 2
    assert "Login Requirement" not in result["missing"]
    assert "Login" in result["needs_clarification"]
    assert result["project_brief"]["login_requirement"] == "Needs clarification"
    assert "User Login" not in result["features"]

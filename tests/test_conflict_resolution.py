from copy import deepcopy

import pytest

from engine.backend import analyze_request, apply_conflict_resolutions


@pytest.mark.parametrize(
    "topic,client_text,expected_field,expected_value",
    [
        (
            "Budget",
            "Build a website. Budget is ₹20,000. Budget is ₹30,000.",
            "budget",
            "₹20,000",
        ),
        (
            "Deadline",
            "Build a website. Deadline is 25 December 2026. Deadline is 30 December 2026.",
            "deadline",
            "25 December 2026",
        ),
        (
            "Page Count",
            "Build a website. It should have 5 pages. It should have 8 pages.",
            "page_count",
            "5 pages",
        ),
        (
            "Technology",
            "Build a website using Python. Build with React.",
            "technology",
            "Python",
        ),
        (
            "Login",
            "Build a website. Users should be able to log in. Login functionality is not required.",
            "login_requirement",
            "Required",
        ),
    ],
)
def test_selected_first_statement_updates_project_brief(
    topic, client_text, expected_field, expected_value
):
    result = analyze_request(client_text)
    conflict = next(c for c in result["conflicts"] if c["topic"] == topic)

    updated = apply_conflict_resolutions(
        result, {topic: conflict["statements"][0]}
    )

    assert updated["project_brief"][expected_field] == expected_value
    assert next(c for c in updated["conflicts"] if c["topic"] == topic)["status"] == "Resolved"
    assert topic not in updated["needs_clarification"]


@pytest.mark.parametrize(
    "topic,client_text,feature",
    [
        (
            "Login",
            "Build a website. Users should be able to log in. Login functionality is not required.",
            "User Login",
        ),
        (
            "Payment",
            "Build an e-commerce website. Payment integration is required. Payment is not required.",
            "Payment Integration",
        ),
        (
            "Responsive Design",
            "Build a website. It must be responsive. The website should not be responsive.",
            "Responsive Design",
        ),
    ],
)
def test_selecting_negative_statement_removes_feature(topic, client_text, feature):
    result = analyze_request(client_text)
    conflict = next(c for c in result["conflicts"] if c["topic"] == topic)

    negative_statement = conflict["statements"][-1]
    updated = apply_conflict_resolutions(
        result, {topic: negative_statement}
    )

    assert feature not in updated["features"]
    assert feature not in updated["project_brief"]["features"]


def test_unresolved_conflict_remains_needs_client_clarification():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    updated = apply_conflict_resolutions(result, {})

    assert "Budget" in updated["needs_clarification"]
    assert updated["project_brief"]["budget"] == "Needs clarification"


def test_original_analysis_is_not_mutated():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )
    original = deepcopy(result)
    conflict = result["conflicts"][0]

    apply_conflict_resolutions(
        result, {"Budget": conflict["statements"][0]}
    )

    assert result == original


def test_invalid_statement_does_not_resolve_conflict():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    updated = apply_conflict_resolutions(
        result, {"Budget": "Budget is ₹50,000."}
    )

    assert "Budget" in updated["needs_clarification"]
    assert updated["project_brief"]["budget"] == "Needs clarification"


def test_resolved_decision_is_recorded_as_user_selected_not_confirmed():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )
    conflict = next(c for c in result["conflicts"] if c["topic"] == "Budget")
    selected = conflict["statements"][0]

    updated = apply_conflict_resolutions(result, {"Budget": selected})

    decision = next(
        item for item in updated["evidence"]
        if item.get("status") == "User-selected decision"
        and item.get("field") == "Budget"
    )
    assert decision["value"] == selected
    assert "not independently verified" in decision["detail"]
    assert not any(
        item.get("status") == "Confirmed" and item.get("source") == selected
        for item in updated["evidence"]
    )


def test_positive_responsive_resolution_adds_responsive_deliverable():
    result = analyze_request(
        "Build a website. It must be responsive. The website should not be responsive."
    )
    conflict = next(
        c for c in result["conflicts"] if c["topic"] == "Responsive Design"
    )

    updated = apply_conflict_resolutions(
        result, {"Responsive Design": conflict["statements"][0]}
    )

    names = [item["name"] for item in updated["deliverables"]]
    assert "Responsive Design" in updated["features"]
    assert "Responsive layout verification" in names


def test_negative_responsive_resolution_removes_responsive_deliverable():
    result = analyze_request(
        "Build a website. It must be responsive. The website should not be responsive."
    )
    conflict = next(
        c for c in result["conflicts"] if c["topic"] == "Responsive Design"
    )

    updated = apply_conflict_resolutions(
        result, {"Responsive Design": conflict["statements"][-1]}
    )

    names = [item["name"] for item in updated["deliverables"]]
    assert "Responsive Design" not in updated["features"]
    assert "Responsive layout verification" not in names


def test_completed_deliverable_status_is_preserved_after_resolution():
    result = analyze_request(
        "Build a website. It must be responsive. The website should not be responsive."
    )
    result["deliverables"][0]["completed"] = True
    conflict = next(
        c for c in result["conflicts"] if c["topic"] == "Responsive Design"
    )

    updated = apply_conflict_resolutions(
        result, {"Responsive Design": conflict["statements"][0]}
    )

    first_name = result["deliverables"][0]["name"]
    first_updated = next(
        item for item in updated["deliverables"] if item["name"] == first_name
    )
    assert first_updated["completed"] is True


def test_resolving_budget_removes_it_from_missing():
    result = analyze_request(
        "Build a website. Budget is ₹10,000. Budget is ₹15,000."
    )
    conflict = next(
        c for c in result["conflicts"] if c["topic"] == "Budget"
    )

    updated = apply_conflict_resolutions(
        result, {"Budget": conflict["statements"][0]}
    )

    assert "Budget" not in updated["missing"]
    assert updated["project_brief"]["budget"] == "₹10,000"
    assert updated["needs_clarification"] == []


def test_resolving_login_and_budget_together():
    result = analyze_request(
        "Build a website. "
        "Login is required. "
        "Login is not required. "
        "Budget is ₹10,000. "
        "Budget is ₹15,000."
    )

    resolutions = {
        conflict["topic"]: conflict["statements"][0]
        for conflict in result["conflicts"]
        if conflict["topic"] in ("Login", "Budget")
    }

    updated = apply_conflict_resolutions(result, resolutions)

    assert "User Login" in updated["features"]
    assert updated["project_brief"]["login_requirement"] == "Required"
    assert updated["project_brief"]["budget"] == "₹10,000"
    assert updated["needs_clarification"] == []
    assert all(
        conflict["status"] == "Resolved"
        for conflict in updated["conflicts"]
    )

from engine.backend import analyze_request


def test_conflicting_budget_is_not_marked_missing():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    assert "Budget" not in result["missing"]
    assert "Budget" in result["needs_clarification"]


def test_conflicting_technology_is_not_marked_missing():
    result = analyze_request(
        "Build a website. Use Python. Use React."
    )

    assert "Technology" not in result["missing"]
    assert "Technology" in result["needs_clarification"]


def test_conflicting_login_is_not_marked_missing():
    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )

    assert "Login Requirement" not in result["missing"]
    assert "Login" in result["needs_clarification"]


def test_genuinely_missing_budget_stays_missing():
    result = analyze_request("Build a website for students.")

    assert "Budget" in result["missing"]
    assert "Budget" not in result["needs_clarification"]


def test_genuinely_missing_technology_stays_missing():
    result = analyze_request("Build a website for students.")

    assert "Technology" in result["missing"]
    assert "Technology" not in result["needs_clarification"]


def test_genuinely_missing_login_stays_missing():
    result = analyze_request("Build a website for students.")

    assert "Login Requirement" in result["missing"]
    assert "Login" not in result["needs_clarification"]


def test_conflicts_and_missing_fields_are_separate():
    result = analyze_request(
        "Build a website for students. "
        "Budget is ₹20,000. Budget is ₹30,000. "
        "Use Python. Use React."
    )

    assert "Budget" in result["needs_clarification"]
    assert "Technology" in result["needs_clarification"]
    assert "Target Audience" not in result["missing"]
    assert "Deadline" in result["missing"]


def test_project_brief_contains_clarification_fields():
    result = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000."
    )

    assert "Budget" in result["project_brief"]["needs_clarification"]


def test_json_has_separate_missing_and_clarification_lists():
    result = analyze_request(
        "Build a website. Use Python. Use React."
    )

    assert "Technology" not in result["missing"]
    assert "Technology" in result["needs_clarification"]

from engine.classifier import classify_request
from engine.questions import generate_questions
from engine.backend import analyze_request


def test_mobile_app_audience_is_detected():
    result = classify_request(
        "Develop a simple mobile app for college students."
    )
    assert "Target Audience" not in result["missing"]


def test_mobile_app_does_not_require_website_page_count():
    result = classify_request(
        "Develop a mobile app for college students."
    )
    assert "Page Count" not in result["missing"]


def test_platform_and_responsive_requirements_are_extracted():
    request = (
        "Develop a mobile app for college students.\n"
        "The app should support Android and iOS.\n"
        "The app must be responsive."
    )
    result = classify_request(request)

    assert "The app should support Android and iOS." in result["confirmed"]
    assert "The app must be responsive." in result["confirmed"]


def test_mobile_app_questions_do_not_mention_website_pages():
    result = classify_request(
        "Develop a simple mobile app for college students."
    )
    questions = generate_questions(result)

    assert not any("pages should the website" in q for q in questions)


def test_website_still_checks_page_count():
    result = classify_request("Build a website for a bakery.")
    assert "Page Count" in result["missing"]


def test_ecommerce_project_type_is_extracted():
    from engine.extractor import extract_requirements

    result = extract_requirements(
        "I need an e-commerce website for selling handmade jewellery."
    )

    assert any("e-commerce website" in item.lower() for item in result)


def test_product_search_and_payment_integration_are_extracted():
    from engine.extractor import extract_requirements

    result = extract_requirements(
        "The website should include product search and payment integration."
    )

    assert any("product search" in item.lower() for item in result)
    assert any("payment integration" in item.lower() for item in result)


def test_structured_project_type_and_features():
    from engine.backend import analyze_request

    result = analyze_request(
        "I need an e-commerce website for selling handmade jewellery. "
        "The website should include product search and payment integration."
    )

    assert result["project_type"] == "E-commerce Website"
    assert "Product Search" in result["features"]
    assert "Payment Integration" in result["features"]


def test_structured_fields_have_evidence_sources():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build an e-commerce website. Include product search."
    )

    structured = [
        item for item in result["evidence"]
        if item["status"] == "Structured"
    ]

    assert any(item.get("field") == "Project Type" for item in structured)
    assert any(item.get("value") == "Product Search" for item in structured)
    assert all(item.get("source") for item in structured)


def test_login_not_required_is_not_detected_as_user_login_feature():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Login is not required."
    )

    assert "User Login" not in result["features"]
    assert result["conflicts"] == []


def test_payment_conflict_has_no_duplicate_statements():
    from engine.backend import analyze_request

    result = analyze_request(
        "Payment is required. No payment is required."
    )

    conflict = next(
        item for item in result["conflicts"]
        if item["topic"] == "Payment"
    )

    assert len(conflict["statements"]) == 2
    assert len(set(conflict["statements"])) == 2


def test_admin_dashboard_feature_is_detected():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website with admin dashboard."
    )

    assert "Admin Dashboard" in result["features"]


def test_login_conflict_does_not_confirm_user_login_feature():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )

    assert any(
        item["topic"] == "Login"
        for item in result["conflicts"]
    )

    assert "User Login" not in result["features"]


def test_payment_requirement_is_detected_as_feature():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Payment is required."
    )

    assert "Payment Integration" in result["features"]


def test_login_conflict_statements_are_not_confirmed():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )

    assert not any(
        "Login is required" in item
        for item in result["confirmed"]
    )
    assert not any(
        "Login is not required" in item
        for item in result["confirmed"]
    )


def test_login_conflict_appears_in_evidence_as_conflict():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )

    conflict_evidence = [
        item for item in result["evidence"]
        if item["status"] == "Conflict"
    ]

    assert len(conflict_evidence) == 2


def test_payment_conflict_does_not_confirm_payment_feature():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Payment is required. No payment is required."
    )

    assert "Payment Integration" not in result["features"]


def test_responsive_conflict_is_detected():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. It must be responsive. It should not be responsive."
    )

    assert any(
        item["topic"] == "Responsive Design"
        for item in result["conflicts"]
    )


def test_deliverables_are_generated():
    from engine.backend import analyze_request

    result = analyze_request("Build a website for a bakery.")

    assert result["deliverables"]
    assert all(
        "name" in item and "completed" in item
        for item in result["deliverables"]
    )


def test_project_brief_is_generated():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website for students. Budget is ₹20,000. "
        "The website should have 5 pages."
    )

    brief = result["project_brief"]

    assert brief["project_type"] == "Website"
    assert brief["budget"] == "₹20,000"
    assert brief["page_count"] == "5 pages"


def test_markdown_brief_contains_deliverables():
    from engine.backend import analyze_request
    from engine.brief import render_markdown_brief

    result = analyze_request("Build a website.")

    markdown = render_markdown_brief(
        result["project_brief"],
        result["deliverables"],
    )

    assert "# Project Brief" in markdown
    assert "## Deliverables" in markdown

def test_project_brief_marks_login_as_not_required():
    from engine.backend import analyze_request

    result = analyze_request("Build a website. Login is not required.")

    assert result["project_brief"]["login_requirement"] == "Not required"


def test_project_brief_marks_login_as_required():
    from engine.backend import analyze_request

    result = analyze_request("Build a website. Login is required.")

    assert result["project_brief"]["login_requirement"] == "Required"


def test_negative_responsive_statement_is_not_detected_as_feature():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. The website should not be responsive."
    )

    assert "Responsive Design" not in result["features"]


def test_positive_responsive_statement_is_still_detected():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. The website should be responsive."
    )

    assert "Responsive Design" in result["features"]


def test_non_responsive_website_excludes_responsive_deliverable():
    result = analyze_request(
        "Build a website. The website should not be responsive."
    )

    names = [item["name"] for item in result["deliverables"]]
    assert "Responsive layout verification" not in names
    assert "Responsive design verification" not in names


def test_responsive_website_includes_responsive_deliverable():
    result = analyze_request(
        "Build a website. The website should be responsive."
    )

    names = [item["name"] for item in result["deliverables"]]
    assert "Responsive layout verification" in names


def test_responsive_design_is_not_required_excludes_deliverable():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Responsive design is not required."
    )

    assert "Responsive Design" not in result["features"]

    names = [item["name"] for item in result["deliverables"]]

    assert "Responsive layout verification" not in names
    assert "Responsive design verification" not in names


def test_deadline_without_by_is_detected():
    from engine.backend import analyze_request

    result = analyze_request("Build a website. Deadline is 25 December 2026.")
    assert "Deadline" not in result["missing"]
    assert result["project_brief"]["deadline"] == "25 December 2026"


def test_deadline_with_colon_is_detected():
    from engine.backend import analyze_request

    result = analyze_request("Build a website. Deadline: 25 December 2026.")
    assert "Deadline" not in result["missing"]
    assert result["project_brief"]["deadline"] == "25 December 2026"


def test_due_date_is_detected():
    from engine.backend import analyze_request

    result = analyze_request("Build a website. Due date is 25 December 2026.")
    assert "Deadline" not in result["missing"]
    assert result["project_brief"]["deadline"] == "25 December 2026"


def test_target_audience_is_normalized():
    from engine.backend import analyze_request

    result = analyze_request("Build a website for students.")
    assert result["project_brief"]["target_audience"] == "Students"


def test_college_target_audience_is_normalized():
    from engine.backend import analyze_request

    result = analyze_request("Build a website for college students.")
    assert result["project_brief"]["target_audience"] == "College Students"


def test_responsive_deliverable_is_absent_when_not_specified():
    from engine.backend import analyze_request

    result = analyze_request("Build a website.")
    names = [item["name"] for item in result["deliverables"]]

    assert "Responsive layout verification" not in names
    assert "Responsive design verification" not in names

def test_deadline_is_in_confirmed_requirements():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Deadline is 25 December 2026."
    )

    assert "Deadline is 25 December 2026." in result["confirmed"]
    assert "Deadline" not in result["missing"]


def test_deadline_has_evidence_traceability():
    from engine.backend import analyze_request

    result = analyze_request(
        "Build a website. Deadline is 25 December 2026."
    )

    deadline_evidence = [
        item for item in result["evidence"]
        if item.get("source") == "Deadline is 25 December 2026."
    ]

    assert deadline_evidence
    assert deadline_evidence[0]["status"] == "Confirmed"

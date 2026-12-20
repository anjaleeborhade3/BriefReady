import pytest
from engine.backend import analyze_request

def test_empty_request():
    with pytest.raises(ValueError):
        analyze_request("   ")

def test_website_request_is_extracted():
    result = analyze_request("Build a modern website for my bakery.")
    assert any("website" in item.lower() for item in result["confirmed"])

def test_page_count_and_budget_are_confirmed():
    result = analyze_request(
        "Build a website. The website should have 5 pages. Budget is ₹20,000."
    )
    assert any("5 pages" in item.lower() for item in result["confirmed"])
    assert any("20,000" in item for item in result["confirmed"])
    assert "Budget" not in result["missing"]
    assert "Page Count" not in result["missing"]

def test_vague_terms_are_unclear():
    result = analyze_request("Build a modern website as soon as possible.")
    assert "modern" in result["unclear"]
    assert "as soon as possible" in result["unclear"]

def test_asap_does_not_count_as_exact_deadline():
    result = analyze_request("Build a website as soon as possible.")
    assert "Deadline" in result["missing"]

def test_explicit_login_is_confirmed():
    result = analyze_request("Build a website. Login is required.")
    assert any("Login is required" in item for item in result["confirmed"])
    assert "Login Requirement" not in result["missing"]

def test_login_conflict_is_detected_and_question_generated():
    result = analyze_request(
        "Build a website. Login is required. Login is not required."
    )
    assert result["conflicts"]
    assert result["conflicts"][0]["topic"] == "Login"
    assert len(result["conflicts"][0]["statements"]) == 2
    assert any("conflicting statements" in q for q in result["questions"])

def test_missing_information_has_no_source():
    result = analyze_request("Build a website.")
    missing_items = [
        item for item in result["evidence"]
        if item["status"] == "Missing"
    ]
    assert missing_items
    assert all(item["source"] is None for item in missing_items)

def test_exact_deadline_is_not_missing():
    result = analyze_request("Build a website. Deadline is by 25 December 2026.")
    assert "Deadline" not in result["missing"]

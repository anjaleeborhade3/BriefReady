from engine.backend import analyze_request
from engine.templates import get_template_request


def test_sign_in_paraphrase_is_detected_as_login():
    result = analyze_request(
        "Build a website. Customers can sign in to their account."
    )

    assert "User Login" in result["features"]
    assert "Login Requirement" not in result["missing"]
    assert result["project_brief"]["login_requirement"] == "Required"


def test_log_in_paraphrase_is_detected_as_login():
    result = analyze_request(
        "Build a website. Users can log in to access their dashboard."
    )

    assert "User Login" in result["features"]
    assert "Login Requirement" not in result["missing"]


def test_login_not_required_is_not_marked_missing():
    result = analyze_request(
        "Build a website. Login is not required."
    )

    assert "User Login" not in result["features"]
    assert "Login Requirement" not in result["missing"]
    assert result["project_brief"]["login_requirement"] == "Not required"


def test_login_remains_missing_when_not_mentioned():
    result = analyze_request("Build a website for students.")

    assert "Login Requirement" in result["missing"]
    assert result["project_brief"]["login_requirement"] == "Not specified"


def test_login_feature_evidence_contains_original_sentence():
    sentence = "Customers can sign in to their account."
    result = analyze_request(f"Build a website. {sentence}")

    feature_evidence = [
        item for item in result["evidence"]
        if item.get("field") == "Feature"
        and item.get("value") == "User Login"
    ]

    assert feature_evidence
    assert any(item["source"] == sentence for item in feature_evidence)


def test_teachers_are_recognized_as_target_audience():
    result = analyze_request("Build a website for teachers.")

    assert result["project_brief"]["target_audience"] == "Teachers"
    assert "Target Audience" not in result["missing"]


def test_beginners_are_recognized_as_target_audience():
    result = analyze_request("Build a website for beginners.")

    assert result["project_brief"]["target_audience"] == "Beginners"
    assert "Target Audience" not in result["missing"]


def test_users_cannot_log_in_is_not_detected_as_login():
    result = analyze_request("Build a website. Users cannot log in.")
    assert "User Login" not in result["features"]
    assert result["project_brief"]["login_requirement"] == "Not specified"
    assert "Login Requirement" in result["missing"]


def test_users_cant_sign_in_is_not_detected_as_login():
    result = analyze_request("Build a website. Users can't sign in.")
    assert "User Login" not in result["features"]
    assert result["project_brief"]["login_requirement"] == "Not specified"
    assert "Login Requirement" in result["missing"]


def test_users_unable_to_log_in_is_not_detected_as_login():
    result = analyze_request("Build a website. Users are unable to log in.")
    assert "User Login" not in result["features"]
    assert result["project_brief"]["login_requirement"] == "Not specified"
    assert "Login Requirement" in result["missing"]


def test_audience_sentences_are_extracted_for_all_supported_groups():
    from engine.extractor import extract_requirements

    samples = [
        "Build a website for teachers.",
        "Build a website for beginners.",
        "Build a website for school students.",
        "Build a website for college students.",
        "Build a website for employees.",
        "Build a website for developers.",
    ]

    for request in samples:
        assert request in extract_requirements(request)


def test_generic_login_requirement_remains_missing():
    result = analyze_request(
        "Build a website. Please confirm the login requirement."
    )

    assert "Login Requirement" in result["missing"]
    assert "User Login" not in result["features"]


def test_generic_authentication_requirement_remains_missing():
    result = analyze_request(
        "Build a website. Please confirm the authentication requirement."
    )

    assert "Login Requirement" in result["missing"]
    assert "User Login" not in result["features"]


def test_website_template_contains_only_starter_request():
    assert get_template_request("Website") == "Build a website."


def test_ecommerce_template_contains_only_starter_request():
    assert (
        get_template_request("E-commerce Website")
        == "Build an e-commerce website."
    )


def test_mobile_template_contains_only_starter_request():
    assert (
        get_template_request("Mobile Application")
        == "Build a mobile application."
    )


def test_clarification_sentence_does_not_count_as_requirements():
    result = analyze_request(
        "Build a website. Please confirm the target audience, budget, "
        "deadline, page count, technology and login requirement."
    )

    assert result["confirmed"] == ["Build a website."]
    assert "Target Audience" in result["missing"]
    assert "Login Requirement" in result["missing"]
    assert result["features"] == []


def test_explicit_authentication_requirement_is_consistent():
    result = analyze_request("Build a website. Authentication is required.")
    assert "User Login" in result["features"]
    assert "Login Requirement" not in result["missing"]
    assert result["project_brief"]["login_requirement"] == "Required"


def test_inability_does_not_override_explicit_login_requirement():
    result = analyze_request(
        "Build a website. Users cannot log in. Login is required."
    )
    assert "User Login" in result["features"]
    assert result["project_brief"]["login_requirement"] == "Required"

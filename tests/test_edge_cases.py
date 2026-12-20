from engine.classifier import classify_request
from engine.questions import generate_questions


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

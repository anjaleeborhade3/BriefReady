from engine.backend import analyze_request


def test_conflicting_values_need_clarification_in_brief():
    request = (
        "Build a website. Budget is ₹20,000. Budget is ₹30,000. "
        "Deadline is 25 December 2026. Deadline is 30 December 2026. "
        "It should have 5 pages. It should have 8 pages. "
        "Use Python. Use React."
    )
    brief = analyze_request(request)["project_brief"]

    for field in ("budget", "deadline", "page_count", "technology"):
        assert brief[field] == "Needs clarification"


def test_course_and_study_material_features_are_detected():
    result = analyze_request(
        "Build a website for students. "
        "Students should browse courses and access study materials."
    )

    assert "Course Browsing" in result["features"]
    assert "Study Materials Access" in result["features"]
    detected = [
        item for item in result["evidence"]
        if item.get("field") == "Feature"
        and item.get("value") in ("Course Browsing", "Study Materials Access")
    ]
    assert len(detected) == 2

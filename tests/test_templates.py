import pytest

from engine.templates import (
    get_template_names,
    get_template_request,
)


def test_three_reusable_templates_are_available():
    assert set(get_template_names()) == {
        "Website",
        "E-commerce Website",
        "Mobile Application",
    }


@pytest.mark.parametrize(
    ("project_type", "expected"),
    [
        ("Website", "website"),
        ("E-commerce Website", "e-commerce website"),
        ("Mobile Application", "mobile application"),
    ],
)
def test_template_request_contains_project_type(project_type, expected):
    assert expected in get_template_request(project_type).lower()


def test_unknown_template_is_rejected():
    with pytest.raises(ValueError):
        get_template_request("Unknown Project")

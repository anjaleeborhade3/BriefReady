"""Reusable starter templates for common project types."""

PROJECT_TEMPLATES = {
    "Website": {
        "description": "Basic Website",
        "request": "Build a website.",
    },
    "E-commerce Website": {
        "description": "Online Shopping Website",
        "request": "Build an e-commerce website.",
    },
    "Mobile Application": {
        "description": "Mobile App",
        "request": "Build a mobile application.",
    },
}


def get_template_names():
    return list(PROJECT_TEMPLATES.keys())


def get_template_request(project_type):
    template = PROJECT_TEMPLATES.get(project_type)
    if template is None:
        raise ValueError("Unknown project template.")
    return template["request"]

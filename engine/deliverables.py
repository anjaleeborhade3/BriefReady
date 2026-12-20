import re


def generate_deliverables(project_type, features, request=""):
    responsive_not_required = bool(re.search(
        r"\bresponsive\s+design\s+(?:is\s+)?not\s+(?:required|needed)\b|"
        r"\b(?:should|must)\s+not\s+be\s+responsive\b|"
        r"\bnot\s+responsive\b",
        request,
        re.IGNORECASE,
    ))

    items = [
        "Project requirements document",
        "UI/UX design and wireframes",
        "Application development",
        "Functional testing",
        "Final project documentation",
    ]

    if project_type in ("Website", "Web Application", "E-commerce Website"):
        items.extend([
            "Website pages and navigation",
            "Browser compatibility testing",
        ])

        if not responsive_not_required:
            items.append("Responsive layout verification")

    if project_type == "Mobile Application":
        items.extend([
            "Mobile screen designs",
            "Device compatibility testing",
            "Mobile application build",
        ])

    feature_items = {
        "User Login": "User authentication and login workflow",
        "Payment Integration": "Payment integration and transaction testing",
        "Product Search": "Product search functionality",
        "Shopping Cart": "Shopping cart functionality",
        "Order Tracking": "Order tracking functionality",
        "Responsive Design": "Responsive design verification",
        "Admin Dashboard": "Admin dashboard functionality",
    }

    for feature in features:
        if feature == "Responsive Design" and responsive_not_required:
            continue

        item = feature_items.get(feature)
        if item and item not in items:
            items.append(item)

    return list(dict.fromkeys(items))

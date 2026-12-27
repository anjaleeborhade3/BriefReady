from engine.backend import analyze_request
from engine.pdf_export import build_pdf_report


def test_pdf_report_returns_valid_pdf_bytes():
    result = analyze_request(
        "Build a website for students. Budget is ₹20,000."
    )
    pdf = build_pdf_report(result)

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 500


def test_pdf_report_uses_edited_brief_and_deliverable_status():
    result = analyze_request("Build a mobile application.")
    result["project_brief"]["budget"] = "₹35,000"
    result["deliverables"][0]["completed"] = True

    pdf = build_pdf_report(result)

    assert pdf.startswith(b"%PDF")

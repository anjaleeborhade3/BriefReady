from engine.state import (
    preserve_deliverable_statuses,
    sync_deliverables_from_session,
)


def test_checkbox_state_syncs_even_when_another_page_is_open():
    result = {
        "deliverables": [
            {"name": "Functional testing", "completed": False},
            {"name": "Documentation", "completed": False},
        ]
    }
    session = {
        "deliverable_3_0": True,
        "deliverable_3_1": False,
    }

    updated = sync_deliverables_from_session(result, session, 3)

    assert updated["deliverables"][0]["completed"] is True
    assert updated["deliverables"][1]["completed"] is False
    assert result["deliverables"][0]["completed"] is False


def test_conflict_resolution_preserves_status_for_matching_items_only():
    current = {
        "deliverables": [
            {"name": "Functional testing", "completed": True},
            {"name": "Old removed task", "completed": True},
        ]
    }
    updated = {
        "deliverables": [
            {"name": "Functional testing", "completed": False},
            {"name": "New task", "completed": False},
        ]
    }

    result = preserve_deliverable_statuses(updated, current)

    assert result["deliverables"] == [
        {"name": "Functional testing", "completed": True},
        {"name": "New task", "completed": False},
    ]


def test_resolutions_survive_navigation_and_preserve_unrelated_edits():
    from engine.backend import analyze_request
    from engine.state import sync_workspace_state

    base = analyze_request(
        "Build a website. Budget is ₹20,000. Budget is ₹30,000. "
        "Login is required. Login is not required."
    )
    import copy
    session = {
        "conflict_generation": 4,
        "conflict_base_result": base,
        "brief_result": copy.deepcopy(base),
    }
    session["brief_result"]["project_brief"]["target_audience"] = "Teachers"
    budget_index = next(i for i, c in enumerate(base["conflicts"]) if c["topic"] == "Budget")
    login_index = next(i for i, c in enumerate(base["conflicts"]) if c["topic"] == "Login")
    budget = base["conflicts"][budget_index]["statements"][1]
    login = base["conflicts"][login_index]["statements"][0]
    session[f"conflict_resolution_4_{budget_index}"] = budget
    session["deliverable_4_0"] = True
    result = sync_workspace_state(session)
    assert result["project_brief"]["budget"] == "₹30,000"
    assert result["project_brief"]["target_audience"] == "Teachers"
    assert result["deliverables"][0]["completed"]

    # Streamlit removes widgets that are absent on another page.
    session.pop(f"conflict_resolution_4_{budget_index}")
    assert sync_workspace_state(session)["project_brief"]["budget"] == "₹30,000"
    session["brief_result"]["project_brief"]["technology"] = "Custom stack"
    session[f"conflict_resolution_4_{login_index}"] = login
    result = sync_workspace_state(session)
    assert result["project_brief"]["login_requirement"] == "Required"
    assert result["project_brief"]["budget"] == "₹30,000"
    assert result["project_brief"]["technology"] == "Custom stack"
    assert result["project_brief"]["target_audience"] == "Teachers"
    assert sync_workspace_state(session) == result
    session[f"conflict_resolution_4_{login_index}"] = "Unresolved"
    result = sync_workspace_state(session)
    assert result["project_brief"]["login_requirement"] == "Needs clarification"
    assert result["project_brief"]["budget"] == "₹30,000"


def test_exports_use_synchronized_resolved_brief():
    import copy
    import json
    import shutil
    import subprocess
    import pytest
    from engine.backend import analyze_request
    from engine.exports import build_json_export, build_markdown_export
    from engine.pdf_export import build_pdf_report
    from engine.state import sync_workspace_state

    base = analyze_request("Build a website. Budget is $100. Budget is $200.")
    session = {
        "conflict_generation": 1,
        "conflict_base_result": base,
        "brief_result": copy.deepcopy(base),
        "conflict_resolution_1_0": "Budget is $200.",
    }
    session["brief_result"]["project_brief"]["target_audience"] = "Teachers"
    sync_workspace_state(session)
    del session["conflict_resolution_1_0"]
    result = sync_workspace_state(session)
    assert json.loads(build_json_export(result))["project_brief"]["budget"] == "$200"
    markdown = build_markdown_export(result)
    assert "$200" in markdown and "Teachers" in markdown
    pdf = build_pdf_report(result)
    assert pdf.startswith(b"%PDF")
    if shutil.which("pdftotext"):
        extracted = subprocess.run(
            ["pdftotext", "-", "-"], input=pdf, capture_output=True, check=True
        ).stdout.decode()
        assert "$200" in extracted and "Teachers" in extracted
    else:
        pytest.skip("PDF text verification requires pdftotext")


def test_streamlit_navigation_keeps_decisions_and_edits():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py").run()
    app.text_area(key="project_request_input").set_value(
        "Build a website. Budget is $100. Budget is $200."
    )
    next(button for button in app.button if button.label == "Generate Project Brief").click().run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    decision = next(widget for widget in app.selectbox if widget.label == "Decision for Budget")
    decision.set_value("Budget is $200.").run()
    app.radio(key="main_navigation").set_value("Project Brief").run()
    next(widget for widget in app.text_input if widget.label == "Target Audience").set_value("Teachers")
    next(button for button in app.button if button.label == "Update Project Brief").click().run()
    app.radio(key="main_navigation").set_value("Workspace").run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    decision = next(widget for widget in app.selectbox if widget.label == "Decision for Budget")
    assert decision.value == "Budget is $200."
    decision.set_value("Budget is $100.").run()
    app.radio(key="main_navigation").set_value("Project Brief").run()
    assert next(widget for widget in app.text_input if widget.label == "Budget").value == "$100"
    assert next(widget for widget in app.text_input if widget.label == "Target Audience").value == "Teachers"
    assert not app.exception


def test_ask_client_survives_analysis_workspace_navigation():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py").run()
    app.text_area(key="project_request_input").set_value(
        "Build a website. Budget is $100. Budget is $200."
    )
    next(button for button in app.button if button.label == "Generate Project Brief").click().run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    decision = next(widget for widget in app.selectbox if widget.label == "Decision for Budget")
    decision.set_value("Ask client").run()
    app.radio(key="main_navigation").set_value("Workspace").run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    decision = next(widget for widget in app.selectbox if widget.label == "Decision for Budget")
    assert decision.value == "Ask client"
    assert app.session_state["brief_result"]["conflicts"][0]["status"] == "Needs client clarification"
    decision.set_value("Budget is $200.").run()
    app.radio(key="main_navigation").set_value("Workspace").run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    decision = next(widget for widget in app.selectbox if widget.label == "Decision for Budget")
    assert decision.value == "Budget is $200."
    decision.set_value("Ask client").run()
    app.radio(key="main_navigation").set_value("Workspace").run()
    app.radio(key="main_navigation").set_value("Analysis").run()
    assert next(widget for widget in app.selectbox if widget.label == "Decision for Budget").value == "Ask client"
    assert app.session_state["brief_result"]["conflicts"][0]["status"] == "Needs client clarification"
    assert not app.exception

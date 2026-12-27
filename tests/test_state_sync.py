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

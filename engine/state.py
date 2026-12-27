import copy


def sync_deliverables_from_session(result, session_state, generation):
    """Copy current checkbox values into the analysis result."""
    updated = copy.deepcopy(result)

    for index, item in enumerate(updated.get("deliverables", [])):
        key = f"deliverable_{generation}_{index}"
        if key in session_state:
            item["completed"] = bool(session_state[key])

    return updated


def preserve_deliverable_statuses(updated, current):
    """Preserve completion by name without restoring removed deliverables."""
    result = copy.deepcopy(updated)
    statuses = {
        item.get("name"): bool(item.get("completed", False))
        for item in current.get("deliverables", [])
    }

    for item in result.get("deliverables", []):
        item["completed"] = statuses.get(
            item.get("name"), bool(item.get("completed", False))
        )

    return result

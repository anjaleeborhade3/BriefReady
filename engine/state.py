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


def apply_resolutions_preserving_edits(base, current, selections, previous):
    """Rebuild decisions while retaining edits outside the changed topics."""
    from .backend import apply_conflict_resolutions

    updated = apply_conflict_resolutions(base, selections)
    current_brief = current.get("project_brief", {})
    brief = copy.deepcopy(current_brief)
    fields = {
        "Login": "login_requirement",
        "Budget": "budget",
        "Deadline": "deadline",
        "Page Count": "page_count",
        "Technology": "technology",
    }
    feature_topics = {
        "Login": "User Login",
        "Payment": "Payment Integration",
        "Responsive Design": "Responsive Design",
    }
    changed = {
        topic for topic in set(previous) | set(selections)
        if previous.get(topic) != selections.get(topic)
    }
    for topic in changed:
        field = fields.get(topic)
        if field:
            brief[field] = updated["project_brief"].get(field, "")
        feature = feature_topics.get(topic)
        if feature:
            items = [item.strip() for item in brief.get("features", "").split(",")
                     if item.strip() and item.strip() != feature]
            if feature in updated.get("features", []):
                items.append(feature)
            brief["features"] = ", ".join(items)
    if changed:
        brief["needs_clarification"] = updated["project_brief"]["needs_clarification"]
    updated["project_brief"] = brief
    return preserve_deliverable_statuses(updated, current)


def sync_workspace_state(session):
    """Synchronize visible widgets and retain decisions when widgets disappear."""
    generation = session.get("conflict_generation", 0)
    result = sync_deliverables_from_session(session["brief_result"], session, generation)
    previous = session.get("conflict_resolutions", {})
    selections = dict(previous)
    base = session.get("conflict_base_result")
    for index, conflict in enumerate((base or {}).get("conflicts", [])):
        key = f"conflict_resolution_{generation}_{index}"
        if key not in session:
            continue
        topic = conflict["topic"]
        selection = session[key]
        if selection == "Ask client" or selection in conflict.get("statements", []):
            selections[topic] = selection
        else:
            selections.pop(topic, None)
    if base is not None and selections != previous:
        result = apply_resolutions_preserving_edits(base, result, selections, previous)
        # Checklist indices may change when decisions change the suggested tasks.
        for key in list(session.keys()):
            if key.startswith(f"deliverable_{generation}_"):
                del session[key]
    session["brief_result"] = result
    session["conflict_resolutions"] = selections
    return result

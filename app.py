import logging
import streamlit as st

from engine.backend import analyze_request
from engine.exports import build_json_export, build_markdown_export


st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide",
)

st.title("📋 BriefReady")
st.subheader("Turn vague project requests into structured project briefs.")

st.write(
    "Paste a client's project request. BriefReady identifies "
    "confirmed, unclear and missing information, detects conflicts "
    "and prepares an editable project brief."
)

request = st.text_area(
    "Project Request",
    height=200,
    placeholder="Example: Build a modern website for my bakery...",
)

if st.button("Generate Project Brief", type="primary"):
    if not request.strip():
        st.warning("Please enter a project request.")
    else:
        try:
            st.session_state["brief_result"] = analyze_request(request)
            for key in list(st.session_state.keys()):
                if key.startswith("deliverable_"):
                    del st.session_state[key]
            st.rerun()
        except Exception:
            logging.exception("BriefReady analysis failed")
            st.error("Analysis could not be completed. Please review the request and try again.")


if "brief_result" in st.session_state:
    result = st.session_state["brief_result"]

    st.divider()
    st.header("Original Client Request")
    st.code(result["original_request"], language="text")

    st.divider()
    st.header("Analysis Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.success("CONFIRMED")
        if result["confirmed"]:
            for item in result["confirmed"]:
                st.write("✓", item)
        else:
            st.info("No confirmed requirements.")

    with col2:
        st.warning("UNCLEAR")
        if result["unclear"]:
            for item in result["unclear"]:
                st.write("?", item)
        else:
            st.info("No vague terms detected.")

    with col3:
        st.error("MISSING")
        if result["missing"]:
            for item in result["missing"]:
                st.write("—", item)
        else:
            st.info("No genuinely missing fields.")

    needs_clarification = result.get("needs_clarification", [])
    if needs_clarification:
        st.warning("NEEDS CLIENT CLARIFICATION")
        for item in needs_clarification:
            st.write("⚠", item)

    st.divider()
    st.header("Structured Project Requirements")

    st.write("**Project Type:**", result["project_type"] or "Not identified")

    if result["features"]:
        for feature in result["features"]:
            st.write("✓", feature)
    else:
        st.info("No supported features identified.")

    st.divider()
    st.header("Conflict Detection")

    if result["conflicts"]:
        for conflict in result["conflicts"]:
            st.error(f'{conflict["topic"]}: {conflict["status"]}')
            for statement in conflict["statements"]:
                st.write("•", statement)
    else:
        st.success("No supported conflicts detected.")

    st.divider()
    st.header("Evidence Traceability")

    for index, item in enumerate(result["evidence"]):
        heading = (
            f'{item["status"]}: '
            f'{item.get("value") or item.get("source") or item.get("field")}'
        )
        with st.expander(heading):
            st.write(item["detail"])
            if item.get("source"):
                st.caption("Source: " + item["source"])

    st.divider()
    st.header("Client Clarification Questions")

    prioritized_questions = result.get("prioritized_questions", [])

    if prioritized_questions:
        for index, item in enumerate(prioritized_questions, 1):
            priority = item["priority"]
            question = item["question"]

            if priority == "High":
                st.error(f"High Priority | {index}. {question}")
            elif priority == "Medium":
                st.warning(f"Medium Priority | {index}. {question}")
            else:
                st.info(f"Low Priority | {index}. {question}")

            st.caption(item.get("reason", "Client clarification required."))
    elif result.get("questions"):
        for index, question in enumerate(result["questions"], 1):
            st.write(f"{index}. {question}")
    else:
        st.info("No clarification questions generated.")

    st.divider()
    st.header("Editable Project Brief")

    original = result["project_brief"]

    with st.form("edit_project_brief"):
        project_type = st.text_input(
            "Project Type", value=original["project_type"]
        )
        overview = st.text_area(
            "Project Overview",
            value=original["project_overview"],
            height=120,
        )

        col_a, col_b = st.columns(2)

        with col_a:
            budget = st.text_input("Budget", value=original["budget"])
            audience = st.text_input(
                "Target Audience", value=original["target_audience"]
            )
            deadline = st.text_input(
                "Deadline", value=original["deadline"]
            )
            page_count = st.text_input(
                "Page Count", value=original["page_count"]
            )

        with col_b:
            technology = st.text_input(
                "Technology", value=original["technology"]
            )
            login = st.text_input(
                "Login Requirement", value=original["login_requirement"]
            )
            features = st.text_input(
                "Features", value=original["features"]
            )

        save_brief = st.form_submit_button("Update Project Brief")

    if save_brief:
        result["project_brief"] = {
            "project_type": project_type,
            "project_overview": overview,
            "budget": budget,
            "target_audience": audience,
            "deadline": deadline,
            "page_count": page_count,
            "technology": technology,
            "login_requirement": login,
            "features": features,
        }
        st.session_state["brief_result"] = result
        st.success("Project brief updated.")
        st.rerun()

    st.divider()
    st.header("Suggested Project Deliverables")
    st.info("These are suggested tasks generated from the project type and detected features. They are not client-confirmed requirements; review them before approval.")

    deliverables = []

    for index, item in enumerate(result["deliverables"]):
        key = f"deliverable_{index}"
        completed = st.checkbox(
            item["name"],
            value=st.session_state.get(key, item["completed"]),
            key=key,
        )
        deliverables.append({
            "name": item["name"],
            "completed": completed,
        })

    result["deliverables"] = deliverables
    st.session_state["brief_result"] = result

    result["deliverables"] = deliverables
    st.session_state["brief_result"] = result
    markdown_brief = build_markdown_export(result)

    st.divider()
    st.header("Export Project Brief")

    st.subheader("Markdown Preview")
    st.caption(
        "Use the copy icon on the preview to copy the complete project brief."
    )
    st.code(markdown_brief, language="markdown")

    json_export = build_json_export(result)

    export_col1, export_col2 = st.columns(2)

    with export_col1:
        st.download_button(
            "Download Analysis as JSON",
            data=json_export,
            file_name="briefready_analysis.json",
            mime="application/json",
            key="download_briefready_json",
            use_container_width=True,
        )

    with export_col2:
        st.download_button(
            "Download Project Brief as Markdown",
            data=markdown_brief,
            file_name="briefready_project_brief.md",
            mime="text/markdown",
            key="download_briefready_markdown",
            use_container_width=True,
        )

st.caption("BriefReady | Rule-based project brief analysis")

import json
import streamlit as st

from engine.backend import analyze_request
from engine.brief import render_markdown_brief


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
        except Exception as error:
            st.error(f"Analysis failed: {error}")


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
            st.info("No missing fields detected.")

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

    if result["questions"]:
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
    st.header("Project Deliverables Checklist")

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

    markdown_brief = render_markdown_brief(
        result["project_brief"],
        deliverables,
    )

    st.divider()
    st.header("Export Project Brief")

    st.subheader("Markdown Preview")
    st.code(markdown_brief, language="markdown")

    export_data = dict(result)

    st.download_button(
        "Download Analysis as JSON",
        data=json.dumps(export_data, indent=2, ensure_ascii=False),
        file_name="briefready_analysis.json",
        mime="application/json",
    )

    st.download_button(
        "Download Project Brief as Markdown",
        data=markdown_brief,
        file_name="briefready_project_brief.md",
        mime="text/markdown",
    )

st.caption("BriefReady | Rule-based project brief analysis")

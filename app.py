import copy
import logging

import streamlit as st

from engine.backend import analyze_request, apply_conflict_resolutions
from engine.templates import get_template_names, get_template_request
from engine.pdf_export import build_pdf_report
from engine.exports import build_json_export, build_markdown_export
from engine.state import sync_deliverables_from_session, preserve_deliverable_statuses



def _apply_resolutions_preserving_edits(base_result, selections):
    """Apply conflict decisions without losing saved user edits or checklist status."""
    current = st.session_state.get("brief_result", {})
    generation = st.session_state.get("conflict_generation", 0)

    if isinstance(current, dict):
        current = sync_deliverables_from_session(
            current, st.session_state, generation
        )

    updated = apply_conflict_resolutions(base_result, selections)

    if isinstance(current, dict):
        if st.session_state.get("brief_draft_edited", False):
            updated["project_brief"] = copy.deepcopy(
                current.get("project_brief", {})
            )

        updated = preserve_deliverable_statuses(updated, current)

    return updated


def _sync_conflict_resolution_state():
    """Synchronize conflict widget choices with the current analysis."""
    base_result = st.session_state.get("conflict_base_result")
    if base_result is None:
        return

    generation = st.session_state.get("conflict_generation", 0)
    selections = {}

    for index, conflict in enumerate(base_result.get("conflicts", [])):
        key = f"conflict_resolution_{generation}_{index}"
        selected = st.session_state.get(key, "Unresolved")
        if selected in conflict.get("statements", []):
            selections[conflict["topic"]] = selected

    st.session_state["brief_result"] = (
        _apply_resolutions_preserving_edits(base_result, selections)
    )
    st.session_state["conflict_resolutions"] = selections




st.set_page_config(
    page_title="BriefReady | Clarity Canvas",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- THEME ----------

st.markdown("""
<style>
:root {
    --br-canvas: #F5F7FA;
    --br-surface: #FFFFFF;
    --br-navy: #243B53;
    --br-teal: #258C87;
    --br-amber: #E6A23C;
    --br-coral: #D66C63;
    --br-text: #243B53;
    --br-muted: #627D98;
}
.stApp {
    background: var(--br-canvas);
    color: var(--br-text);
}
[data-testid="stSidebar"] {
    background: var(--br-surface);
}
[data-testid="stHeader"] {
    background: transparent;
}
.br-hero {
    padding: 1.5rem 1.7rem;
    border-radius: 18px;
    background: var(--br-surface);
    border: 1px solid rgba(98,125,152,.18);
    margin-bottom: 1.2rem;
}
.br-eyebrow {
    color: var(--br-teal);
    font-size: .78rem;
    font-weight: 700;
    letter-spacing: .12em;
    text-transform: uppercase;
}
.br-card {
    background: var(--br-surface);
    border: 1px solid rgba(98,125,152,.2);
    border-radius: 14px;
    padding: 1rem 1.1rem;
    min-height: 110px;
}
.br-card h3 {
    font-size: .88rem;
    letter-spacing: .08em;
    margin: 0 0 .65rem 0;
}
.br-card p {
    color: var(--br-muted);
    margin: 0;
}
.br-section-note {
    color: var(--br-muted);
    font-size: .9rem;
}
div.stButton > button[kind="primary"] {
    background: var(--br-teal);
    border-color: var(--br-teal);
}
div[data-testid="stDownloadButton"] button {
    border-color: var(--br-teal);
}
@media (prefers-color-scheme: dark) {
    .br-system-theme {
        --br-canvas: #101820;
        --br-surface: #1B2733;
        --br-navy: #30485D;
        --br-teal: #42B7AD;
        --br-amber: #E9B65C;
        --br-coral: #E78378;
        --br-text: #E7EEF5;
        --br-muted: #B0C1D1;
    }
}
.br-dark-theme {
    --br-canvas: #101820;
    --br-surface: #1B2733;
    --br-navy: #30485D;
    --br-teal: #42B7AD;
    --br-amber: #E9B65C;
    --br-coral: #E78378;
    --br-text: #E7EEF5;
    --br-muted: #B0C1D1;
}
.br-light-theme {
    --br-canvas: #F5F7FA;
    --br-surface: #FFFFFF;
    --br-navy: #243B53;
    --br-teal: #258C87;
    --br-amber: #E6A23C;
    --br-coral: #D66C63;
    --br-text: #243B53;
    --br-muted: #627D98;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 📋 BriefReady")
    st.caption("Clarity Canvas")
    theme_choice = st.selectbox(
        "Appearance",
        ["System default", "Light", "Dark"],
        key="theme_choice",
    )

theme_values = {
    "Light": """
        --br-canvas: #F5F7FA;
        --br-surface: #FFFFFF;
        --br-navy: #243B53;
        --br-teal: #258C87;
        --br-amber: #E6A23C;
        --br-coral: #D66C63;
        --br-text: #243B53;
        --br-muted: #627D98;
    """,
    "Dark": """
        --br-canvas: #101820;
        --br-surface: #1B2733;
        --br-navy: #30485D;
        --br-teal: #42B7AD;
        --br-amber: #E9B65C;
        --br-coral: #E78378;
        --br-text: #E7EEF5;
        --br-muted: #B0C1D1;
    """,
}

if theme_choice == "System default":
    theme_css = """
    .stApp {
        --br-canvas: #F5F7FA;
        --br-surface: #FFFFFF;
        --br-navy: #243B53;
        --br-teal: #258C87;
        --br-amber: #E6A23C;
        --br-coral: #D66C63;
        --br-text: #243B53;
        --br-muted: #627D98;
    }
    @media (prefers-color-scheme: dark) {
        .stApp {
            --br-canvas: #101820;
            --br-surface: #1B2733;
            --br-navy: #30485D;
            --br-teal: #42B7AD;
            --br-amber: #E9B65C;
            --br-coral: #E78378;
            --br-text: #E7EEF5;
            --br-muted: #B0C1D1;
        }
    }
    """
else:
    theme_css = f".stApp {{ {theme_values[theme_choice]} }}"

if theme_choice == "Light":
    theme_css += """
    .stApp,
    .stApp p,
    .stApp span,
    .stApp label,
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stWidgetLabel"] {
        color: #243B53 !important;
    }

    .stApp input,
    .stApp textarea,
    .stApp [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #243B53 !important;
        border-color: #B0BEC9 !important;
    }

    .stApp input::placeholder,
    .stApp textarea::placeholder {
        color: #627D98 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
    }
    """

if theme_choice == "Light":
    theme_css += """
    /* Secondary buttons */
    div.stButton > button:not([kind="primary"]) {
        background-color: #E8F0F5 !important;
        color: #243B53 !important;
        border: 1px solid #A9BAC8 !important;
        font-weight: 700 !important;
    }
    div.stButton > button:not([kind="primary"]) * {
        color: #243B53 !important;
    }

    /* Informational messages */
    [data-testid="stAlert"] {
        background-color: #EAF1F6 !important;
        border: 1px solid #B7C8D6 !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: #243B53 !important;
        opacity: 1 !important;
    }

    /* Workspace helper text */
    .br-section-note,
    .br-hero p {
        color: #40566B !important;
        font-weight: 500 !important;
    }
    """

st.markdown(
    f"<style>{theme_css}</style>",
    unsafe_allow_html=True,
)

# ---------- HEADER AND NAVIGATION ----------

st.markdown("""
<div class="br-hero">
    <div class="br-eyebrow">Project clarity workspace</div>
    <h1 style="margin:.35rem 0;">BriefReady</h1>
    <p style="margin:0;">
        Turn vague client requests into structured, reviewable project briefs.
    </p>
</div>
""", unsafe_allow_html=True)

page = st.radio(
    "Workspace navigation",
    ["Workspace", "Analysis", "Project Brief", "Deliverables"],
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation",
)

# ---------- REUSABLE TEMPLATE AND REQUEST ----------

st.subheader("Start with a project request")

template_col, template_button_col = st.columns([3, 1])

with template_col:
    template_name = st.selectbox(
        "Reusable project template",
        ["Select a template"] + get_template_names(),
        key="template_choice",
    )

with template_button_col:
    st.write("")
    st.write("")
    if st.button("Use Template", use_container_width=True):
        if template_name == "Select a template":
            st.warning("Please select a template first.")
        else:
            st.session_state["project_request_input"] = (
                get_template_request(template_name)
            )
            st.rerun()

request = st.text_area(
    "Project Request",
    height=150,
    placeholder="Example: Build a modern website for my bakery...",
    key="project_request_input",
)

if st.button("Generate Project Brief", type="primary"):
    if not request.strip():
        st.warning("Please enter a project request.")
    else:
        try:
            analysis_result = analyze_request(request)
            st.session_state["conflict_generation"] = (
                st.session_state.get("conflict_generation", 0) + 1
            )
            st.session_state["conflict_base_result"] = copy.deepcopy(
                analysis_result
            )
            st.session_state["conflict_resolutions"] = {}
            st.session_state["brief_draft_edited"] = False
            st.session_state["brief_result"] = copy.deepcopy(
                analysis_result
            )

            for key in list(st.session_state.keys()):
                if key.startswith("deliverable_") or key.startswith(
                    "conflict_resolution_"
                ):
                    del st.session_state[key]

            st.success("Analysis generated successfully.")
            st.rerun()
        except Exception:
            logging.exception("BriefReady analysis failed")
            st.error(
                "Analysis could not be completed. "
                "Please review the request and try again."
            )

# ---------- RESULT STATE AND CONFLICT SYNCHRONIZATION ----------

if "brief_result" not in st.session_state:
    empty_state_text_color = (
        "#243B53" if theme_choice == "Light" else "#F5F7FA"
    )
    st.markdown(
        f"""
        <div style="
            background: var(--br-surface);
            color: {empty_state_text_color};
            border: 1px solid var(--br-teal);
            border-left: 5px solid var(--br-teal);
            border-radius: 10px;
            padding: 14px 18px;
            font-weight: 600;
        ">
            Start by entering a client request or selecting a reusable template.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="br-section-note">Your original request is preserved. '
        'Detected requirements, conflicts and suggested tasks can be '
        'reviewed before using the project report.</p>',
        unsafe_allow_html=True,
    )
    st.stop()

result = st.session_state["brief_result"]
generation = st.session_state.get("conflict_generation", 0)

# Always read the latest checklist values, even on other pages.
result = sync_deliverables_from_session(
    result, st.session_state, generation
)
st.session_state["brief_result"] = result

selected_resolutions = {}

for index, conflict in enumerate(result.get("conflicts", [])):
    widget_key = f"conflict_resolution_{generation}_{index}"
    selection = st.session_state.get(widget_key, "Unresolved")

    if selection in conflict.get("statements", []):
        selected_resolutions[conflict["topic"]] = selection

previous_resolutions = st.session_state.get("conflict_resolutions", {})

if selected_resolutions != previous_resolutions:
    base_result = st.session_state.get("conflict_base_result")
    if base_result is not None:
        result = _apply_resolutions_preserving_edits(
            base_result,
            selected_resolutions,
        )
        st.session_state["brief_result"] = result
        st.session_state["conflict_resolutions"] = (
            selected_resolutions
        )

# ---------- WORKSPACE ----------

if page == "Workspace":
    st.subheader("Workspace overview")

    st.markdown("**Original Client Request**")
    st.code(result.get("original_request", ""), language="text")

    confirmed = result.get("confirmed", [])
    unclear = result.get("unclear", [])
    missing = result.get("missing", [])

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f'<div class="br-card"><h3>CONFIRMED</h3>'
            f'<p>{len(confirmed)} explicitly identified items</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="br-card"><h3>UNCLEAR</h3>'
            f'<p>{len(unclear)} terms need clearer meaning</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="br-card"><h3>MISSING</h3>'
            f'<p>{len(missing)} fields need information</p></div>',
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("### Structured Project Requirements")
    st.write(
        "**Project Type:**",
        result.get("project_type") or "Not identified",
    )

    if result.get("features"):
        for feature in result["features"]:
            st.write("✓", feature)
    else:
        st.info("No supported features identified.")

    if result.get("needs_clarification"):
        st.warning(
            "Needs client clarification: "
            + ", ".join(result["needs_clarification"])
        )

    st.caption(
        "Use the navigation above to review analysis, edit the brief "
        "or track suggested deliverables."
    )

# ---------- ANALYSIS ----------

elif page == "Analysis":
    st.subheader("Requirement analysis")

    # Show manually edited values separately from original client evidence.
    edited_brief = result.get("project_brief", {})
    st.divider()
    st.subheader("Edited Project Brief (Draft)")
    st.caption(
        "Manually edited values are shown here separately. "
        "They do not change the original client-request analysis."
    )

    draft_fields = [
        ("Project Type", "project_type"),
        ("Project Overview", "project_overview"),
        ("Budget", "budget"),
        ("Target Audience", "target_audience"),
        ("Deadline", "deadline"),
        ("Page Count", "page_count"),
        ("Technology", "technology"),
        ("Login Requirement", "login_requirement"),
        ("Features", "features"),
    ]

    for label, key in draft_fields:
        value = edited_brief.get(key, "")
        if value and str(value).strip():
            st.write(f"**{label}:** {value}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Confirmed")
        if result.get("confirmed"):
            for item in result["confirmed"]:
                st.success(item)
        else:
            st.info("No confirmed requirements.")

        st.markdown("### Unclear")
        if result.get("unclear"):
            for item in result["unclear"]:
                st.warning(item)
        else:
            st.info("No vague terms detected.")

    with col2:
        st.markdown("### Missing")
        if result.get("missing"):
            for item in result["missing"]:
                st.error(item)
        else:
            st.info("No genuinely missing fields.")

        st.markdown("### Structured Features")
        if result.get("features"):
            for feature in result["features"]:
                st.write("✓", feature)
        else:
            st.info("No supported features identified.")

    st.divider()
    st.subheader("Conflict Detection and Resolution")

    conflicts = result.get("conflicts", [])

    if conflicts:
        st.caption(
            "Each conflict is independent. Select an original statement "
            "to apply it, or leave it unresolved for the client."
        )

        for index, conflict in enumerate(conflicts):
            topic = conflict["topic"]
            statements = conflict.get("statements", [])
            widget_key = f"conflict_resolution_{generation}_{index}"

            current_selection = st.session_state.get(
                widget_key, "Unresolved"
            )

            if current_selection in statements:
                status = "Resolved"
            else:
                status = "Needs client clarification"

            with st.container(border=True):
                st.markdown(f"**{topic}**")
                if status == "Resolved":
                    st.success(status)
                else:
                    st.warning(status)

                st.markdown("Original statements:")
                for statement in statements:
                    st.write("•", statement)

                options = ["Unresolved", "Ask client"] + statements
                current_index = (
                    options.index(current_selection)
                    if current_selection in options
                    else 0
                )

                st.selectbox(
                    f"Decision for {topic}",
                    options,
                    index=current_index,
                    key=widget_key,
                    on_change=_sync_conflict_resolution_state,
                )
    else:
        st.success("No supported conflicts detected.")

    st.divider()
    st.subheader("Evidence Traceability")

    evidence = result.get("evidence", [])
    if evidence:
        for index, item in enumerate(evidence):
            heading = (
                f'{item.get("status", "Evidence")}: '
                f'{item.get("value") or item.get("source") or item.get("field")}'
            )
            with st.expander(heading):
                st.write(item.get("detail", ""))
                if item.get("source"):
                    st.caption("Source: " + item["source"])
    else:
        st.info("No evidence records available.")

    st.divider()
    st.subheader("Client Clarification Questions")

    questions = result.get("prioritized_questions", [])

    if questions:
        for index, item in enumerate(questions, 1):
            priority = item.get("priority", "Low")
            question = item.get("question", "")

            if priority == "High":
                st.error(f"High Priority | {index}. {question}")
            elif priority == "Medium":
                st.warning(f"Medium Priority | {index}. {question}")
            else:
                st.info(f"Low Priority | {index}. {question}")

            st.caption(
                item.get("reason", "Client clarification required.")
            )
    elif result.get("questions"):
        for index, question in enumerate(result["questions"], 1):
            st.write(f"{index}. {question}")
    else:
        st.info("No clarification questions generated.")

# ---------- EDITABLE PROJECT BRIEF AND PDF ----------

elif page == "Project Brief":
    st.subheader("Editable Project Brief")
    original = result.get("project_brief", {})

    with st.form("edit_project_brief"):
        project_type = st.text_input(
            "Project Type",
            value=original.get("project_type", ""),
        )
        overview = st.text_area(
            "Project Overview",
            value=original.get("project_overview", ""),
            height=120,
        )

        col_a, col_b = st.columns(2)

        with col_a:
            budget = st.text_input(
                "Budget", value=original.get("budget", "")
            )
            audience = st.text_input(
                "Target Audience",
                value=original.get("target_audience", ""),
            )
            deadline = st.text_input(
                "Deadline", value=original.get("deadline", "")
            )
            page_count = st.text_input(
                "Page Count", value=original.get("page_count", "")
            )

        with col_b:
            technology = st.text_input(
                "Technology", value=original.get("technology", "")
            )
            login = st.text_input(
                "Login Requirement",
                value=original.get("login_requirement", ""),
            )
            features = st.text_input(
                "Features", value=original.get("features", "")
            )

        save_brief = st.form_submit_button(
            "Update Project Brief",
            type="primary",
        )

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
            "needs_clarification": original.get(
                "needs_clarification", ""
            ),
        }
        st.session_state["brief_draft_edited"] = True
        st.session_state["brief_result"] = result
        st.success("Project brief updated.")

    st.divider()
    st.subheader("Download Project Report")
    st.caption(
        "The PDF includes the current analysis, conflict decisions, "
        "evidence, clarification questions, edited brief and deliverables."
    )

    try:
        result = st.session_state.get("brief_result", result)
        pdf_data = build_pdf_report(result)
        st.download_button(
            "📄 Download Project Report (PDF)",
            data=pdf_data,
            file_name="BriefReady_Project_Report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key="download_briefready_pdf",
        )

        st.divider()
        st.subheader("Additional Export Formats")

        json_data = build_json_export(result)
        st.download_button(
            "Download Analysis (JSON)",
            data=json_data,
            file_name="briefready_analysis.json",
            mime="application/json",
            use_container_width=True,
            key="download_briefready_json",
        )

        markdown_data = build_markdown_export(result)
        st.download_button(
            "Download Project Brief (Markdown)",
            data=markdown_data,
            file_name="BriefReady_Project_Brief.md",
            mime="text/markdown",
            use_container_width=True,
            key="download_briefready_markdown",
        )
    except Exception:
        logging.exception("Project export generation failed")
        st.error(
            "PDF could not be generated. Please review the report data "
            "and try again."
        )

# ---------- DELIVERABLES ----------

elif page == "Deliverables":
    st.subheader("Suggested Project Deliverables")
    st.info(
        "These are suggested tasks generated from the project type "
        "and detected features. They are not client-confirmed requirements."
    )

    deliverables = []

    for index, item in enumerate(result.get("deliverables", [])):
        key = f"deliverable_{generation}_{index}"

        if key not in st.session_state:
            st.session_state[key] = bool(item.get("completed", False))

        completed = st.checkbox(
            item["name"],
            key=key,
        )

        deliverables.append({
            "name": item["name"],
            "completed": completed,
        })

    result["deliverables"] = deliverables
    st.session_state["brief_result"] = result

    # Keep the latest checklist state available to PDF, JSON and Markdown exports.
    result = st.session_state["brief_result"]

    completed_count = sum(
        1 for item in deliverables if item["completed"]
    )
    total_count = len(deliverables)

    st.divider()
    st.metric(
        "Completed deliverables",
        f"{completed_count} / {total_count}",
    )

    if total_count:
        st.progress(completed_count / total_count)
    else:
        st.info("No suggested deliverables available.")

st.divider()
st.caption(
    "BriefReady | Rule-based project brief analysis | "
    "Review all suggestions before client approval."
)

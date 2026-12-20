import streamlit as st
from engine.backend import analyze_request

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide"
)

st.title("📋 BriefReady")
st.subheader("Turn vague project requests into structured project briefs.")

st.write(
    "Paste your client's project request below. "
    "BriefReady will identify confirmed, unclear and missing information."
)

request = st.text_area(
    "Project Request",
    height=200,
    placeholder="Example: Build a modern website for my bakery..."
)

if st.button("Generate Project Brief", type="primary"):
    if not request.strip():
        st.warning("Please enter a project request.")
    else:
        try:
            st.session_state["brief_result"] = analyze_request(request)
        except Exception as error:
            st.error(f"Analysis failed: {error}")

if "brief_result" in st.session_state:
    result = st.session_state["brief_result"]

    st.divider()
    st.header("Analysis Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.success("CONFIRMED")
        for item in result["confirmed"]:
            st.write("✓", item)

    with col2:
        st.warning("UNCLEAR")
        for item in result["unclear"]:
            st.write("?", item)

    with col3:
        st.error("MISSING")
        for item in result["missing"]:
            st.write("—", item)

    st.divider()
    st.header("Evidence Traceability")

    for item in result["evidence"]:
        with st.expander(
            f'{item["status"]}: {item.get("source") or item.get("field")}'
        ):
            st.write(item["detail"])
            if item.get("source"):
                st.caption("Source: " + item["source"])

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
    st.header("Client Clarification Questions")

    if result["questions"]:
        for index, question in enumerate(result["questions"], 1):
            st.write(f"{index}. {question}")
    else:
        st.info("No clarification questions generated.")

    st.divider()
    st.header("Original Project Request")
    st.write(result["original_request"])

    st.download_button(
        label="Download Analysis as JSON",
        data=__import__("json").dumps(
            result, indent=2, ensure_ascii=False
        ),
        file_name="briefready_analysis.json",
        mime="application/json"
    )

st.caption("BriefReady | AI-assisted project brief analysis")

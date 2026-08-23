import streamlit as st
import difflib

st.set_page_config(
    page_title="Version History & Diff",
    layout="wide",
)

st.title("Version History")

draft_result = st.session_state.get("draft_result")

if not draft_result:
    st.warning("No workflow available.")
    st.stop()

content = draft_result.get("content", {})

current_version = draft_result.get(
    "current_version",
    1,
)

revision_count = draft_result.get(
    "revision_count",
    0,
)

st.write(f"Current Version: **{current_version}**")
st.write(f"Revision Count: **{revision_count}**")

st.subheader("Current Content")

current_body = content.get("body", "")

st.text_area(
    "Content",
    value=current_body,
    height=300,
    disabled=True,
)

st.divider()

st.info(
    "Version diff will use persisted workflow versions "
    "from the LangGraph checkpointer."
)
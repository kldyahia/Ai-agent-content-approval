import streamlit as st
import requests

st.set_page_config(
    page_title="Draft Review",
    layout="wide",
)

st.title("Draft Review")

API_URL = "http://localhost:8000"

workflow_id = st.session_state.get("workflow_id")
draft_result = st.session_state.get("draft_result")

if not workflow_id or not draft_result:
    st.warning("No draft available. Please submit a brief first.")
    st.stop()

# --------------------------------------------------
# Session state
# --------------------------------------------------

if "show_reject" not in st.session_state:
    st.session_state.show_reject = False

if "show_edit" not in st.session_state:
    st.session_state.show_edit = False


# --------------------------------------------------
# Current draft
# --------------------------------------------------

content = draft_result.get("content")

st.subheader("Current Draft")

if content:
    st.write("**Title:**")
    st.write(content.get("title", ""))

    st.write("**Content:**")
    st.write(content.get("body", ""))

    st.write("**Tags:**")
    st.write(content.get("tags", []))

st.write(
    "**Critic Status:**",
    draft_result.get("style_violations", [])
)

st.write(
    "**Revision Count:**",
    draft_result.get("revision_count", 0)
)

st.divider()


# --------------------------------------------------
# Human review buttons
# --------------------------------------------------

st.subheader("Human-in-the-Loop Decision")

col1, col2, col3 = st.columns(3)

with col1:
    approve = st.button(
        "Approve",
        use_container_width=True,
    )

with col2:
    reject = st.button(
        "Reject",
        use_container_width=True,
    )

with col3:
    edit = st.button(
        "Edit",
        use_container_width=True,
    )


# --------------------------------------------------
# Button actions
# --------------------------------------------------

if reject:
    st.session_state.show_reject = True
    st.session_state.show_edit = False
    st.rerun()

if edit:
    st.session_state.show_edit = True
    st.session_state.show_reject = False
    st.rerun()


# --------------------------------------------------
# APPROVE
# --------------------------------------------------

if approve:

    payload = {
        "workflow_id": workflow_id,
        "decision": "approve",
        "feedback": [],
        "edited_content": None,
    }

    try:
        response = requests.post(
            f"{API_URL}/revise",
            json=payload,
            timeout=120,
        )

        if response.status_code == 200:

            result = response.json()

            st.session_state.draft_result = result

            st.session_state.show_reject = False
            st.session_state.show_edit = False

            st.success("Draft approved and published.")

            if result.get("published_path"):
                st.write(
                    f"Published to: `{result['published_path']}`"
                )

        else:
            st.error(response.text)

    except requests.RequestException as exc:
        st.error(f"Backend error: {exc}")


# --------------------------------------------------
# REJECT / REVISE
# --------------------------------------------------

if st.session_state.show_reject:

    st.subheader("Rejection Feedback")

    feedback = st.text_area(
        "Why should this draft be revised?",
        placeholder="Example: Make the copy slightly more concise.",
        key="rejection_feedback",
    )

    col1, col2 = st.columns(2)

    with col1:
        send_revision = st.button(
            "Send to Reviser",
            use_container_width=True,
        )

    with col2:
        cancel_reject = st.button(
            "Cancel",
            use_container_width=True,
        )

    if cancel_reject:
        st.session_state.show_reject = False
        st.rerun()

    if send_revision:

        if not feedback.strip():
            st.warning("Please enter rejection feedback.")
            st.stop()

        payload = {
            "workflow_id": workflow_id,
            "decision": "reject",
            "feedback": [feedback],
            "edited_content": None,
        }

        try:
            response = requests.post(
                f"{API_URL}/revise",
                json=payload,
                timeout=120,
            )

            if response.status_code == 200:

                result = response.json()

                # Store NEW revised draft
                st.session_state.draft_result = result

                # Hide rejection form
                st.session_state.show_reject = False

                st.success(
                    "Draft revised. Please review the new version."
                )

                # IMPORTANT:
                # rerun so the new draft + buttons are displayed
                st.rerun()

            else:
                st.error(response.text)

        except requests.RequestException as exc:
            st.error(f"Backend error: {exc}")


# --------------------------------------------------
# EDIT
# --------------------------------------------------

if st.session_state.show_edit:

    st.subheader("Edit Draft")

    current_body = content.get("body", "")

    edited_content = st.text_area(
        "Edit Content",
        value=current_body,
        height=300,
        key="edited_content",
    )

    col1, col2 = st.columns(2)

    with col1:
        save_edit = st.button(
            "Save Edit",
            use_container_width=True,
        )

    with col2:
        cancel_edit = st.button(
            "Cancel",
            use_container_width=True,
        )

    if cancel_edit:
        st.session_state.show_edit = False
        st.rerun()

    if save_edit:

        if not edited_content.strip():
            st.warning("Content cannot be empty.")
            st.stop()

        payload = {
            "workflow_id": workflow_id,
            "decision": "edit",
            "feedback": [],
            "edited_content": edited_content,
        }

        try:
            response = requests.post(
                f"{API_URL}/revise",
                json=payload,
                timeout=120,
            )

            if response.status_code == 200:

                result = response.json()

                # Store edited version
                st.session_state.draft_result = result

                # Hide editor
                st.session_state.show_edit = False

                st.success(
                    "Edited content saved. Please review it again."
                )

                # IMPORTANT:
                # return to review screen
                st.rerun()

            else:
                st.error(response.text)

        except requests.RequestException as exc:
            st.error(f"Backend error: {exc}")
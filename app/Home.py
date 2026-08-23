import streamlit as st
import requests

st.set_page_config(
    page_title="Content Approval Pipeline",
    layout="wide",
)

st.title("Brief Submission")
st.markdown("Enter the brief details to start the agent workflow.")

API_URL = "http://localhost:8000"

topic = st.text_input("Topic")
constraints = st.text_area("Constraints")
content_type = st.text_input("Content Type", value="marketing")

if st.button("Submit Brief", type="primary"):

    if not topic or not constraints:
        st.error("Please enter both Topic and Constraints.")
    else:
        brief = f"""
Topic: {topic}

Constraints:
{constraints}
"""

        payload = {
            "brief": brief,
            "content_type": content_type,
        }

        try:
            with st.spinner("Running agent workflow..."):
                response = requests.post(
                    f"{API_URL}/draft",
                    json=payload,
                    timeout=120,
                )

            if response.status_code == 200:
                result = response.json()

                st.session_state.workflow_id = result["workflow_id"]
                st.session_state.draft_result = result

                st.success("Draft generated successfully.")

                st.subheader("Generated Draft")

                content = result.get("content")

                if content:
                    st.write("### Title")
                    st.write(content.get("title", ""))

                    st.write("### Body")
                    st.write(content.get("body", ""))

                    st.write("### Status")
                    st.write(result.get("status"))

                    st.write("### Revision Count")
                    st.write(result.get("revision_count", 0))

                st.info(
                    f"Workflow ID: {result['workflow_id']}"
                )

            else:
                st.error(
                    f"Backend error: {response.status_code}"
                )
                st.code(response.text)

        except requests.RequestException as exc:
            st.error(f"Could not connect to backend: {exc}")
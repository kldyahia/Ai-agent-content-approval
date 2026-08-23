import streamlit as st
import requests

st.set_page_config(
    page_title="Cost & Observability",
    layout="wide",
)

st.title("Observability Dashboard")

API_URL = "http://localhost:8000"

# -----------------------------
# Metrics
# -----------------------------

try:
    response = requests.get(
        f"{API_URL}/observability/metrics",
        timeout=10,
    )
    response.raise_for_status()
    metrics = response.json()

except requests.RequestException as exc:
    st.error(f"Could not load metrics: {exc}")
    st.stop()


st.subheader("Workflow Averages")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Runs",
    metrics["total_runs"],
)

col2.metric(
    "Success Rate",
    f"{metrics['success_rate'] * 100:.1f}%",
)

col3.metric(
    "Avg Revisions",
    f"{metrics['average_revisions']:.1f}",
)

'''col4.metric(
    "Avg Cost",
    f"${metrics['average_cost']:.4f}",
)'''

st.divider()

# -----------------------------
# Individual Runs
# -----------------------------

try:
    response = requests.get(
        f"{API_URL}/observability/runs",
        timeout=10,
    )
    response.raise_for_status()
    runs = response.json()

except requests.RequestException as exc:
    st.error(f"Could not load workflow traces: {exc}")
    st.stop()


st.subheader("Recent Workflow Traces")

if not runs:
    st.info("No workflow traces available yet.")
else:
    st.dataframe(
        runs,
        use_container_width=True,
    )
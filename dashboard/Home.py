import os
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="LLM Evaluation Dashboard", page_icon="🧪", layout="wide")
API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
st.title("LLM Response Evaluation")
st.caption("A reviewer-led workspace for recording and analysing structured LLM response assessments.")

try:
    metrics = requests.get(f"{API}/metrics", timeout=8)
    metrics.raise_for_status()
    data = metrics.json()
    c1, c2 = st.columns(2)
    c1.metric("Evaluations recorded", data["total_evaluations"])
    c2.metric("Average score", data["overall_average"] if data["overall_average"] is not None else "—")
    st.subheader("Average score by dimension")
    st.bar_chart(pd.Series(data["dimension_averages"], name="Average (1–5)"))
    if data["category_averages"]:
        st.subheader("Average score by category")
        st.bar_chart(pd.Series(data["category_averages"], name="Average (1–5)"))
except requests.RequestException as exc:
    st.warning(f"Could not reach the API at {API}. Start the API or set API_BASE_URL. Details: {exc}")

st.divider()
st.subheader("Submit a reviewed response")
with st.form("evaluation_form"):
    category = st.text_input("Category", value="general")
    prompt = st.text_area("Prompt")
    response = st.text_area("Candidate response")
    cols = st.columns(4)
    scores = {}
    for col, key, label in zip(cols, ["instruction_following", "accuracy", "relevance", "clarity"],
                               ["Instruction following", "Accuracy", "Relevance", "Clarity"]):
        with col:
            scores[key] = st.slider(label, min_value=1, max_value=5, value=3)
    rationale = st.text_area("Reviewer rationale")
    submitted = st.form_submit_button("Save evaluation", type="primary")
    if submitted:
        payload = {
            "category": category, "prompt": prompt, "response": response,
            **scores, "rationale": rationale
        }
        try:
            result = requests.post(f"{API}/evaluations", json=payload, timeout=15)
            if result.status_code == 201:
                st.success(f"Saved evaluation {result.json()['id']}")
                st.rerun()
            else:
                st.error(result.text)
        except requests.RequestException as exc:
            st.error(f"API request failed: {exc}")

st.divider()
st.subheader("Recent evaluations")
try:
    result = requests.get(f"{API}/evaluations?limit=100", timeout=8)
    result.raise_for_status()
    rows = result.json()
    if rows:
        frame = pd.DataFrame(rows)
        st.dataframe(frame[["created_at", "category", "overall_score", "instruction_following",
                            "accuracy", "relevance", "clarity", "rationale"]],
                     use_container_width=True, hide_index=True)
        with st.expander("View prompts and candidate responses"):
            st.dataframe(frame[["id", "prompt", "response"]], use_container_width=True, hide_index=True)
    else:
        st.info("No evaluations yet. Submit one above or import the sample records.")
except requests.RequestException:
    st.info("Evaluation records will appear here when the API is available.")

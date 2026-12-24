import json

import streamlit as st

from cti.evaluation import MODEL, PROMPT_VERSION, evaluate

st.set_page_config(page_title="Evaluation", layout="wide")
st.title("Evaluation and model operations")
st.caption(
    "Offline suite v1 · Expected first citation, source presence and abstention · No model calls"
)
if st.button("Run regression suite"):
    st.session_state.benchmark = evaluate()
if "benchmark" in st.session_state:
    rows = st.session_state.benchmark
    st.metric("Checks passed", f"{sum(r['Pass'] for r in rows)} / {len(rows)}")
    st.dataframe(rows, hide_index=True, width="stretch")
    st.download_button(
        "Download results",
        json.dumps({"suite": "offline-v1", "results": rows}, indent=2),
        "evaluation.json",
        "application/json",
    )
st.subheader("Model usage this session")
st.text(f"Model: {MODEL or 'Disabled'} · Prompt: {PROMPT_VERSION}")
events = [r for r in st.session_state.get("audit", []) if "model" in r]
if events:
    st.dataframe(events, hide_index=True)
else:
    st.info("No model selections recorded.")

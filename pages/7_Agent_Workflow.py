import streamlit as st

from cti.workflow import run

st.set_page_config(page_title="Agent workflow", layout="wide")
st.title("Agent workflow")
st.caption(
    "LangGraph · Local rules and extractive reporting · Only synthetic or licensed public inputs"
)
q = st.text_input(
    "Investigate a technique or synthetic indicator", "192.0.2.3", max_chars=500
)
if st.button("Run workflow", disabled=not q.strip()):
    result = run(q)
    st.caption(" → ".join(result["trace"]) + f" · {result['elapsed_ms']} ms")
    st.text(result["response"])
    for i, hit in enumerate(result["hits"], 1):
        st.text(f"[{i}] {hit['source']}")

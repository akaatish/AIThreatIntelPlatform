import streamlit as st

from cti.rag import answer, retrieve

st.set_page_config(page_title="AI analyst", layout="wide")
st.title("Intelligence analyst")
st.caption(
    "Local extractive retrieval · Enterprise ATT&CK v18.1 and synthetic reports only. Use public or synthetic questions."
)
q = st.text_input(
    "Question", "Which mitigations are recommended for T1486?", max_chars=500
)
hits = retrieve(q)
st.text(answer(hits))
if hits:
    st.subheader("Sources")
    for i, doc in enumerate(hits, 1):
        st.write(f"[{i}] {doc['id']} · {doc['source']}")
else:
    st.caption("Try a catalog technique ID or an exact synthetic indicator.")

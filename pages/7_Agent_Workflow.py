import streamlit as st

from cti.gateway import TOOLS, decide, propose

st.set_page_config(page_title="Agent workflow", layout="wide")
st.title("Agent workflow")
st.caption(
    "Local MCP tools · Only synthetic or licensed public inputs · Each request needs one approval"
)
session = st.session_state
tool = st.selectbox("Tool", TOOLS)
if tool == "model_select":
    st.warning(
        "Approval sends this question and up to four public or synthetic passages to operator-configured Ollama on this server. The model can only select a passage or abstain."
    )
query = st.text_input("Question or technique ID", "T1486", max_chars=500)
if "pending" in session and (session.pending.query, session.pending.tool) != (
    query,
    tool,
):
    del session.pending
if st.button("Prepare request"):
    try:
        session.pending = propose(tool, query)
    except ValueError as error:
        st.error(str(error))
if "pending" in session:
    req = session.pending
    with st.container(border=True):
        st.subheader("Approval required")
        st.json({"tool": req.tool, "query": req.query})
        st.caption("Read-only · Expires after two minutes")
        a, b = st.columns(2)
        yes = a.button("Approve and run", key="yes" + req.token)
        no = b.button("Reject", key="no" + req.token)
        if yes or no:
            try:
                result = decide(session, req.token, yes)
                session["result"] = result
            except (PermissionError, RuntimeError, TimeoutError, ValueError):
                session["result"] = "Request expired or failed. Prepare a new request."
            st.rerun()
if "result" in session:
    result = session.pop("result")
    if result is None:
        st.info("Rejected without execution.")
    elif isinstance(result, str):
        st.error(result)
    elif "response" in result:
        st.caption(" → ".join(result["trace"]) + f" · {result['elapsed_ms']} ms")
        st.text(result["response"])
        for i, hit in enumerate(result["hits"], 1):
            st.text(f"[{i}] {hit['source']}")
    else:
        st.json(result)
if session.get("audit"):
    with st.expander("Session activity"):
        st.dataframe(session.audit, hide_index=True)

import pandas as pd
import streamlit as st
from stix2.exceptions import STIXError

from cti.exchange import export_iocs
from cti.ioc import LIMIT, analyze, exports

SAMPLE = (
    """Synthetic report
Relay-1[.]example contacted 192.0.2.3.
RELAY-1.example appeared with hxxps://portal-2[.]example/login
Additional address 2001:db8::5
SHA-256 """
    + "ab" * 32
)

st.set_page_config(page_title="IOC analysis", layout="wide")
st.badge("Offline enrichment · Synthetic catalog", color="green")
st.title("IOC analysis")
st.write(
    "Paste synthetic or appropriately licensed public text only. Exclude credentials and confidential information."
)
report = st.text_area("Report", SAMPLE, height=185, max_chars=LIMIT)
st.caption(
    "Edits refresh results on blur. URLs omit queries and fragments. No indicators are contacted."
)
st.session_state["ioc_report"] = report
rows = analyze(report)
if not rows:
    st.info(
        "No supported indicators found. Try a domain, IP address, HTTP(S) URL or file hash."
    )
    st.stop()
a, b, c = st.columns(3)
a.metric("Unique indicators", len(rows), border=True)
b.metric("Total mentions", sum(r["Mentions"] for r in rows), border=True)
c.metric(
    "Catalog matches", sum(bool(r["Catalog sightings"]) for r in rows), border=True
)
st.subheader("Evidence and enrichment")
st.caption(
    "Confidence measures evidence support only. Valid format earns 50 points, an exact catalog match adds 30 and multiple report lines add 10. Unknown severity means no match."
)
frame = pd.DataFrame(rows)
st.dataframe(
    frame,
    hide_index=True,
    width="stretch",
    column_config={
        "Confidence": st.column_config.ProgressColumn(
            min_value=0, max_value=100, format="%d"
        )
    },
)
csv_text, json_text = exports(rows)
with st.container(horizontal=True):
    st.download_button("Download CSV", csv_text, "indicators.csv", "text/csv")
    st.download_button(
        "Download JSON",
        json_text,
        "indicators.json",
        "application/json",
    )

try:
    candidates = export_iocs(rows)
except (STIXError, ValueError):
    st.info(
        "STIX export requires up to 200 valid indicators with values under 4,001 escaped characters."
    )
else:
    st.download_button(
        "Download STIX 2.1", candidates, "candidates.json", "application/json"
    )

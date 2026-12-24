import json
import os

import streamlit as st
from requests import RequestException

from cti.exchange import export_iocs, read_bundle
from cti.ioc import analyze
from cti.taxii import fetch_collection

st.set_page_config(page_title="Intelligence exchange", layout="wide")
st.title("Intelligence exchange")
st.caption(
    "Use only synthetic or appropriately licensed public data. Exclude credentials and confidential information."
)
mode = st.radio(
    "Source",
    ["Synthetic sample", "STIX 2.1 upload", "TAXII 2.1 collection"],
    horizontal=True,
)
if mode == "Synthetic sample":
    if "sample_bundle" not in st.session_state:
        st.session_state.sample_bundle = export_iocs(
            analyze("192.0.2.3 relay-1.example 2001:db8::5")
        )
    bundle = read_bundle(st.session_state.sample_bundle)
elif mode == "STIX 2.1 upload":
    file = st.file_uploader(
        "JSON bundle · 1 MB · up to 200 objects", type=["json"], max_upload_size=1
    )
    if file is None:
        st.stop()
    try:
        bundle = read_bundle(file.getvalue())
    except ValueError as error:
        st.error(str(error))
        st.stop()
else:
    endpoint = os.getenv("CTI_TAXII_OBJECTS_URL")
    if not endpoint:
        st.info(
            "No approved public collection configured. See README for operator setup."
        )
        st.stop()
    if st.button("Read approved collection"):
        st.session_state.pop("collection", None)
        try:
            st.session_state.collection = fetch_collection(endpoint)
        except (RequestException, ValueError, TypeError, RecursionError):
            st.error(
                "Read failed. Check connectivity, TAXII version, collection limits and STIX content."
            )
            st.stop()
    if "collection" not in st.session_state:
        st.stop()
    bundle = st.session_state.collection
    if not bundle:
        st.info("The collection is empty.")
        st.stop()
st.session_state["exchange_bundle"] = json.dumps(bundle).encode()
objects = bundle["objects"]
st.success(f"Parsed {len(objects)} STIX 2.1 objects")
st.dataframe(
    [
        {
            "Type": o["type"],
            "Name": o.get("name", ""),
            "ID": o["id"],
            "Pattern": o.get("pattern", ""),
        }
        for o in objects
    ],
    hide_index=True,
    width="stretch",
)
st.download_button(
    "Download bundle", json.dumps(bundle, indent=2), "bundle.json", "application/json"
)
with st.expander("Inspect JSON"):
    st.json(bundle)

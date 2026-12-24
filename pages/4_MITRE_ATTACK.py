import hashlib
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from cti.attack import DATA, INDEX, SAMPLES, TACTICS, TECH, layer, references, suggest

st.set_page_config(page_title="MITRE ATT&CK", layout="wide")
st.title("MITRE ATT&CK® Enterprise")
st.caption(
    f"Offline v{INDEX['version']} · {len(TECH)} active techniques and sub-techniques · {len(TACTICS)} tactics"
)
with st.expander("Attribution and license"):
    st.text((DATA / INDEX["license"]).read_text())
review, library = st.tabs(["Evidence review", "Enterprise matrix"])
with review:
    source = st.selectbox(
        "Evidence source",
        [
            *SAMPLES,
            "IOC Analysis report",
            "Intelligence Exchange bundle",
            "STIX upload",
        ],
    )
    evidence = []
    if source in SAMPLES:
        st.caption("Synthetic campaign report")
        st.text(SAMPLES[source])
        evidence = suggest(SAMPLES[source])
    elif source == "IOC Analysis report":
        st.caption(
            "Uses the last report in this session. Standalone indicators do not establish behavior."
        )
        evidence = suggest(st.session_state.get("ioc_report", ""))
    else:
        raw = st.session_state.get("exchange_bundle")
        if source == "STIX upload":
            file = st.file_uploader(
                "Public or synthetic STIX 2.1 bundle · 200 objects maximum",
                type=["json"],
                max_upload_size=1,
            )
            raw = file.getvalue() if file else None
        if raw:
            try:
                evidence = references(raw)
            except (ValueError, TypeError, RecursionError):
                st.error("Unable to read STIX attack-pattern references.")
    approved = []
    audit = []
    if not evidence:
        st.info(
            "No supported evidence found. Select a synthetic campaign to try the workflow."
        )
    else:
        st.caption(
            "Review each suggestion. Phrase match 60 · declared ATT&CK reference 70 · matching STIX ID 90 · manual correction 50. Scores are illustrative."
        )
        if len(evidence) > 30:
            st.warning(
                "Showing the first 30 suggestions. Split larger reports for complete review."
            )
        for i, (code, origin, quote, score) in enumerate(evidence[:30]):
            with st.container(border=True):
                st.caption(f"{origin} · Suggested {code} · {score}/100")
                st.text(quote)
                key = hashlib.sha256(
                    json.dumps([source, i, code, origin, quote]).encode()
                ).hexdigest()
                pick = st.selectbox(
                    "Technique",
                    [code, *(k for k in TECH if k != code)],
                    format_func=lambda k: f"{k} · {TECH[k]['name']}",
                    key=key,
                )
                if st.checkbox("Approve mapping", key=key + pick):
                    approved.append((pick, score if code == pick else 50))
                    audit.append(
                        {
                            "source": source,
                            "reference": origin,
                            "excerpt": quote,
                            "suggested": code,
                            "approved": pick,
                            "score": approved[-1][1],
                            "catalog": INDEX["version"],
                            "url": TECH[pick]["url"],
                        }
                    )
    st.session_state["reviewed_samples"] = audit if source in SAMPLES else []
    mapped = {code for code, _ in approved}
    if approved:
        st.download_button(
            "Download evidence with excerpts",
            json.dumps(audit, indent=2),
            "review-evidence.json",
            "application/json",
        )
        st.download_button(
            "Download reviewed Navigator layer",
            json.dumps(layer(source, approved), indent=2),
            "reviewed-layer.json",
            "application/json",
        )
        grid = pd.DataFrame(
            {
                name: [int(p in TECH[k]["phases"]) for k in sorted(mapped)]
                for p, name in TACTICS.items()
            },
            index=sorted(mapped),
        )
        st.subheader("Reviewed technique coverage")
        st.plotly_chart(
            px.imshow(
                grid,
                color_continuous_scale=["#162238", "#43D9BC"],
                zmin=0,
                zmax=1,
                aspect="auto",
            ).update_layout(coloraxis_showscale=False)
        )
        st.caption(
            "Highlighted cells show catalog tactic membership, not detection effectiveness."
        )
with library:
    query = st.text_input("Search technique name or ID").strip().lower()
    phases = st.multiselect("Tactics", list(TACTICS), format_func=TACTICS.get)
    columns = {}
    for p, name in TACTICS.items():
        if not phases or p in phases:
            columns[name] = [
                k
                for k, t in TECH.items()
                if p in t["phases"] and query in (k + " " + t["name"]).lower()
            ]
    choices = sorted(set().union(*columns.values()))
    if choices:
        st.bar_chart(
            pd.Series(
                {name: len(ids) for name, ids in columns.items()}, name="Techniques"
            ),
            height=220,
        )
        st.dataframe(
            pd.DataFrame(
                {
                    name: pd.Series(
                        [f"{k} · {TECH[k]['name']}" for k in ids], dtype=str
                    )
                    for name, ids in columns.items()
                }
            ).fillna(""),
            hide_index=True,
            width="stretch",
        )
        selected = st.selectbox(
            "Inspect technique",
            choices,
            format_func=lambda k: f"{k} · {TECH[k]['name']}",
        )
        t = TECH[selected]
        st.link_button("Official technique reference", t["url"])
        st.caption("Published relationships · independent of the selected campaign")
        st.dataframe(
            pd.DataFrame(
                t["links"], columns=["Relationship source", "ID", "Name", "Reference"]
            ),
            column_config={
                "Reference": st.column_config.LinkColumn(display_text="MITRE")
            },
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("No matching techniques.")

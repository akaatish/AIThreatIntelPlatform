from datetime import timedelta

import plotly.express as px
import streamlit as st

from cti.demo import COLORS, LEVELS, observations, select, summarize

st.set_page_config(page_title="Threat intelligence", page_icon="🛡️", layout="wide")
data = observations()
with st.sidebar:
    st.subheader("Analysis filters")
    days = st.selectbox("Days ending June 30, 2025", [30, 14, 7])
    kind = st.selectbox("Indicator type", ["All", *sorted(data.Type.unique())])
    campaign = st.selectbox("Campaign", ["All", *sorted(data.Campaign.unique())])
    levels = st.multiselect("Severity", LEVELS, placeholder="All severities")
    query = st.text_input("Search indicators", placeholder="e.g. relay-")
    st.caption("Use synthetic values only. Search runs locally.")
st.badge("Synthetic data  ·  June 2025", color="green")
st.title("Threat intelligence overview")
subset = select(data, days, kind, levels, campaign, query)
if subset.empty:
    st.info(
        "No sightings match these filters. Clear the search or broaden your selection."
    )
    st.stop()
table = summarize(subset)
for col, (label, value) in zip(
    st.columns(4),
    [
        ("Unique indicators", len(table)),
        ("Critical indicators", (table.Severity == "Critical").sum()),
        ("Sightings", len(subset)),
        ("Campaigns", table.Campaign.nunique()),
    ],
):
    col.metric(label, int(value), border=True)

left, right = st.columns([2, 1])
daily = subset.groupby(["Date", "Severity"]).size().reset_index(name="Sightings")
palette = dict(zip(LEVELS, COLORS))
timeline = px.bar(
    daily,
    x="Date",
    y="Sightings",
    color="Severity",
    category_orders={"Severity": LEVELS},
    color_discrete_map=palette,
)
timeline.update_xaxes(
    title=None,
    range=[str(data.Date.max() - timedelta(days=days)) + " 12:00", "2025-06-30 12:00"],
    tickformat="%b %d",
    type="date",
)
timeline.update_yaxes(title=None)
timeline.update_layout(legend={"orientation": "h", "title": None, "y": 1.2})
counts = table.Type.value_counts().reset_index(name="Indicators")
ring = px.pie(
    counts,
    names="Type",
    values="Indicators",
    hole=0.67,
    color="Type",
    color_discrete_map={"IPv4": COLORS[3], "URL": COLORS[2], "Domain": COLORS[1]},
)
ring.update_layout(
    legend={"orientation": "h", "y": -0.1, "x": 0.5, "xanchor": "center"}
)
for panel, title, figure in [
    (left, "Daily sightings", timeline),
    (right, "Indicators by type", ring),
]:
    with panel.container(border=True):
        st.subheader(title)
        figure.update_layout(height=285, margin={"l": 10, "r": 10, "t": 25, "b": 10})
        st.plotly_chart(figure, config={"displayModeBar": False})

st.subheader("Indicator inventory")
st.caption(
    "One row per indicator. Sightings and last seen reflect the selected period."
)
st.dataframe(
    table.rename(columns={"Last_seen": "Last seen"}), hide_index=True, width="stretch"
)

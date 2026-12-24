import json
from collections import defaultdict

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from cti.graph import build, export, neighborhood

st.set_page_config(page_title="Knowledge graph", layout="wide")
st.title("Threat intelligence graph")
st.caption(
    "Enterprise ATT&CK v18.1 · Synthetic June 2025 campaigns · Shared techniques do not establish attribution."
)


@st.cache_resource(max_entries=3)
def catalog(reviews):
    return nx.freeze(build(reviews))


reviews = tuple(
    (a["source"], a["approved"], a["reference"])
    for a in st.session_state.get("reviewed_samples", [])
)
graph = catalog(reviews)


def label(n):
    return (
        f"{graph.nodes[n]['kind']} · {n} · {graph.nodes[n]['label']}"
        if n != graph.nodes[n]["label"]
        else f"{graph.nodes[n]['kind']} · {n}"
    )


options = sorted(graph, key=label)
root = st.selectbox(
    "Focus entity", options, index=options.index("T1486"), format_func=label
)
mode = st.radio("Explore", ["Neighbors", "Shortest path"], horizontal=True)
if mode == "Neighbors":
    hops = st.slider("Hops", 1, 3, 1)
    excluded = st.multiselect(
        "Hide entity types", sorted({graph.nodes[n]["kind"] for n in graph})
    )
    view, total = neighborhood(graph, root, hops, excluded)
    st.caption(
        f"{len(view)} of {total} reachable entities shown · Up to 24 per view. Narrow the filters or use shortest path to inspect specific links."
    )
else:
    target = st.selectbox("Destination", options, format_func=label)
    try:
        path = nx.shortest_path(graph.to_undirected(as_view=True), root, target)
    except nx.NetworkXNoPath:
        st.info(
            "No connection. Approve a synthetic campaign mapping in MITRE ATTACK to connect its report to a technique."
        )
        st.stop()
    view = graph.subgraph(path)
st.caption(
    "Traversal works in both directions. The evidence table gives the direction of each relationship."
)
shells = defaultdict(list)
for n, d in nx.single_source_shortest_path_length(view.to_undirected(), root).items():
    shells[d].append(n)
pos = {}
for d, nodes in shells.items():
    for i, n in enumerate(sorted(nodes, key=label)):
        pos[n] = (d, (i - (len(nodes) - 1) / 2) * 1.0)
fig = go.Figure()
for a, b in view.edges:
    fig.add_scatter(
        x=[pos[a][0], pos[b][0]],
        y=[pos[a][1], pos[b][1]],
        mode="lines",
        line={"color": "#536884", "width": 1},
        showlegend=False,
        hoverinfo="skip",
    )
for kind in sorted({view.nodes[n]["kind"] for n in view}):
    nodes = [n for n in pos if view.nodes[n]["kind"] == kind]
    fig.add_scatter(
        x=[pos[n][0] for n in nodes],
        y=[pos[n][1] for n in nodes],
        mode="markers+text",
        name=kind,
        text=[view.nodes[n]["label"][:28] for n in nodes],
        textposition="middle right",
        hovertext=[label(n) for n in nodes],
        hoverinfo="text",
        marker={"size": [18 if n == root else 11 for n in nodes]},
    )
fig.update_xaxes(visible=False, range=[-0.15, max(shells) + 0.85])
fig.update_yaxes(visible=False)
fig.update_layout(
    height=max(350, 32 * max(map(len, shells.values())) + 120),
    margin={"l": 5, "r": 5, "t": 10, "b": 5},
    legend={"orientation": "h"},
)
st.plotly_chart(fig)
st.subheader("Relationship evidence")
if view.number_of_edges():
    st.dataframe(
        [
            {
                "From": label(a),
                "Relationship": attr["relation"],
                "To": label(b),
                "Evidence": attr["evidence"],
            }
            for a, b, attr in view.edges(data=True)
        ],
        hide_index=True,
        width="stretch",
    )
else:
    st.info("No relationships in this view.")
st.download_button(
    "Download visible graph",
    json.dumps(export(view), indent=2),
    "graph.json",
    "application/json",
)

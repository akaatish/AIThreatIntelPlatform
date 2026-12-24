import networkx as nx
from streamlit.testing.v1 import AppTest

from cti.graph import build, export, neighborhood


def test_isolation_and_path():
    graph = build()
    assert not nx.has_path(graph.to_undirected(as_view=True), "Copper Finch", "T1486")
    reviewed = build([("Polar Reed", "T1486", "Line 1")])
    assert reviewed.has_edge("report:Polar Reed", "T1486")
    assert not reviewed.has_edge("Polar Reed", "T1486")
    assert sum(a["kind"] == "IOC" for _, a in graph.nodes(data=True)) == 120


def test_view():
    view, total = neighborhood(build(), "T1486", 2, ["Tool"])
    assert total > len(view) and len(view) <= 24
    assert nx.is_weakly_connected(view)
    assert all(a["kind"] != "Tool" for _, a in view.nodes(data=True))
    assert all(a["evidence"] for a in export(view)["graph"]["edges"])


def test_graph_app():
    app = AppTest.from_file("../pages/5_Knowledge_Graph.py", default_timeout=25).run()
    assert not app.exception and app.get("plotly_chart")
    app.radio[0].set_value("Shortest path").run()
    app.selectbox[1].select("Copper Finch").run()
    assert app.info and not app.exception

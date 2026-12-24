"""Directed evidence graph with bounded, type-balanced display views."""

from collections import defaultdict
from itertools import zip_longest

import networkx as nx

from cti.attack import DATA, INDEX, SAMPLES, TECH
from cti.demo import observations, summarize

KINDS = {
    "intrusion-set": "Group",
    "malware": "Malware",
    "tool": "Tool",
    "campaign": "Campaign",
    "course-of-action": "Mitigation",
    "x-mitre-detection-strategy": "Detection",
}


def build(reviews=()):
    graph = nx.DiGraph()
    for code, t in TECH.items():
        graph.add_node(code, label=t["name"], kind="Technique", url=t["url"])
        for kind, key, name, url in t["links"]:
            graph.add_node(key, label=name, kind=KINDS[kind], url=url)
            verb = {"Mitigation": "mitigates", "Detection": "detects"}.get(
                KINDS[kind], "uses"
            )
            graph.add_edge(key, code, relation=verb, evidence=t["url"])
    for campaign, report in SAMPLES.items():
        graph.add_node(campaign, label=campaign, kind="Demo campaign")
        graph.add_node("report:" + campaign, label=campaign + " report", kind="Report")
        graph.add_edge(
            "report:" + campaign, campaign, relation="documents", evidence=report
        )
    for row in summarize(observations()).itertuples():
        graph.add_node(row.Indicator, label=row.Indicator, kind="IOC")
        graph.add_edge(
            row.Campaign,
            row.Indicator,
            relation="associated with",
            evidence=f"Synthetic June 2025 · {row.Sightings} sightings · {row.Severity}",
        )
    for campaign, code, line in reviews:
        if campaign in SAMPLES and code in TECH:
            graph.add_edge(
                "report:" + campaign,
                code,
                relation="reviewed mapping",
                evidence=f"{campaign} · {line}",
            )
    return graph


def neighborhood(graph, root, hops, excluded, limit=24):
    paths = nx.single_source_shortest_path(
        nx.subgraph_view(
            graph.to_undirected(as_view=True),
            filter_node=lambda n: n == root or graph.nodes[n]["kind"] not in excluded,
        ),
        root,
        cutoff=hops,
    )
    groups = defaultdict(list)
    for n in sorted(paths, key=lambda n: (len(paths[n]), n)):
        if n != root:
            groups[graph.nodes[n]["kind"]].append(n)
    chosen = [root]
    for batch in zip_longest(*groups.values()):
        for node in batch:
            if len(chosen) >= limit:
                break
            if node:
                missing = [n for n in paths[node] if n not in chosen]
                if len(chosen) + len(missing) <= limit:
                    chosen.extend(missing)
        if len(chosen) >= limit:
            break
    return graph.subgraph(chosen), len(paths)


def export(view):
    return {
        "enterprise": INDEX["version"],
        "license": (DATA / "MITRE-LICENSE.txt").read_text(),
        "graph": nx.node_link_data(view, edges="edges"),
    }

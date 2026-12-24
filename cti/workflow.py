"""Bounded, stateless analyst workflow. Only the question crosses the entry boundary."""

from time import perf_counter
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from cti.ioc import extract
from cti.rag import answer, retrieve


class State(TypedDict, total=False):
    question: str
    indicators: list
    hits: list
    response: str
    route: str


def triage(state):
    indicators = list(extract(state["question"]))
    return {
        "indicators": indicators,
        "route": "indicator" if indicators else "reference",
    }


def indicator(state):
    hits = []
    for _, value in state["indicators"][:4]:
        hits.extend(h for h in retrieve(value) if h["id"] == value)
    return {"hits": hits}


def reference(state):
    return {"hits": retrieve(state["question"])}


def report(state):
    return {"response": answer(state["hits"])}


def compile_workflow():
    graph = StateGraph(State)
    for node in (triage, indicator, reference, report):
        graph.add_node(node)
    graph.add_edge(START, "triage")
    graph.add_conditional_edges(
        "triage", lambda s: s["route"], ["indicator", "reference"]
    )
    for agent in ("indicator", "reference"):
        graph.add_edge(agent, "report")
    graph.add_edge("report", END)
    return graph.compile()


FLOW = compile_workflow()


def run(question):
    if not isinstance(question, str) or not question.strip() or len(question) > 500:
        raise ValueError("Supply 1–500 characters.")
    trace = []
    state = {}
    start = perf_counter()
    for update in FLOW.stream(
        {"question": question}, config={"recursion_limit": 5}, stream_mode="updates"
    ):
        for name, patch in update.items():
            state.update(patch)
            trace.append(name)
    return {
        **state,
        "trace": trace,
        "elapsed_ms": round((perf_counter() - start) * 1000, 2),
    }

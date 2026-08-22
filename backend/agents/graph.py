"""
The LangGraph wiring. Five nodes, each one responsibility:

    crawler -> (has_changed?) -> diff -> (has_changed?) -> impact -> contradiction -> finalizer

A crawl that finds nothing new, or a diff that turns out to be cosmetic,
short-circuits straight to END — impact and contradiction assessment
only ever run on confirmed real changes, which is also what keeps LLM
usage inside the free tier.
"""

import uuid

from langfuse.decorators import langfuse_context, observe
from langgraph.graph import END, START, StateGraph

from agents.nodes.contradiction import contradiction_node
from agents.nodes.crawler import crawler_node
from agents.nodes.differ import diff_node
from agents.nodes.finalizer import finalizer_node
from agents.nodes.impact import impact_node
from agents.state import SentinelState


def build_graph():
    graph = StateGraph(SentinelState)

    graph.add_node("crawler", crawler_node)
    graph.add_node("differ", diff_node)
    graph.add_node("impact", impact_node)
    graph.add_node("contradiction", contradiction_node)
    graph.add_node("finalizer", finalizer_node)

    graph.add_edge(START, "crawler")
    graph.add_conditional_edges(
        "crawler",
        lambda s: "differ" if s["has_changed"] else END,
    )
    graph.add_conditional_edges(
        "differ",
        lambda s: "impact" if s["has_changed"] else END,
    )
    graph.add_edge("impact", "contradiction")
    graph.add_edge("contradiction", "finalizer")
    graph.add_edge("finalizer", END)

    return graph.compile()


@observe(name="sentinel_bootstrap_run")
def run_pipeline_from_content(source: dict, previous_content: str, current_content: str) -> SentinelState:
    """
    Runs diff -> impact -> contradiction -> finalizer directly against
    two already-known content versions, skipping crawler_node's live
    fetch entirely. This is what the historical bootstrap script uses:
    it already has two Wayback Machine snapshots in hand and just needs
    the same analysis a live crawl would get.
    """
    run_id = str(uuid.uuid4())
    langfuse_context.update_current_trace(
        name=f"bootstrap:{source['id']}",
        metadata={"source_id": source["id"], "jurisdiction": source["jurisdiction"], "run_id": run_id},
    )
    state: SentinelState = {
        "source_id": source["id"],
        "jurisdiction": source["jurisdiction"],
        "regulator_body": source["regulator_body"],
        "url": source["url"],
        "run_id": run_id,
        "current_content": current_content,
        "previous_content": previous_content,
        "current_hash": "",
        "previous_hash": "",
        "has_changed": False,
        "diff": None,
        "impacts": {},
        "contradictions": [],
        "status": "diffing",
        "error": None,
    }

    state = diff_node(state)
    if not state["has_changed"]:
        return state

    state = impact_node(state)
    state = contradiction_node(state)
    state = finalizer_node(state)
    return state


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


@observe(name="sentinel_run")
def run_pipeline(source: dict) -> SentinelState:
    """
    Runs the full pipeline for a single source. `source` is one entry
    from sources.yaml (or the `sources` DB table) — needs id,
    jurisdiction, regulator_body, and url at minimum.

    This is the trace root: everything crawler_node through
    finalizer_node does nests under one Langfuse trace per call.
    """
    run_id = str(uuid.uuid4())
    langfuse_context.update_current_trace(
        name=f"crawl:{source['id']}",
        metadata={"source_id": source["id"], "jurisdiction": source["jurisdiction"], "run_id": run_id},
    )

    initial_state: SentinelState = {
        "source_id": source["id"],
        "jurisdiction": source["jurisdiction"],
        "regulator_body": source["regulator_body"],
        "url": source["url"],
        "run_id": run_id,
        "current_content": "",
        "previous_content": "",
        "current_hash": "",
        "previous_hash": "",
        "has_changed": False,
        "diff": None,
        "impacts": {},
        "contradictions": [],
        "status": "crawling",
        "error": None,
    }

    graph = get_graph()
    return graph.invoke(initial_state)

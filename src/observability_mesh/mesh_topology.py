"""Compiled five-stage sequential LangGraph mesh automatically traced via LangSmith."""

from typing import Any

from langgraph.graph import END, START, StateGraph

from observability_mesh.mesh_stages import MeshStageExecutors
from observability_mesh.mesh_state import ResearchMeshState


def construct_observability_mesh() -> Any:
    """Wire sequential multi-vendor stages into a compiled LangGraph executable."""
    executors = MeshStageExecutors()
    workflow_def = StateGraph(ResearchMeshState)

    workflow_def.add_node("intent_refiner", executors.stage_refine_intent)
    workflow_def.add_node("corpus_lookup", executors.stage_lookup_corpus)
    workflow_def.add_node("live_web_search", executors.stage_fetch_live_web)
    workflow_def.add_node("evidence_reconciler", executors.stage_reconcile_evidence)
    workflow_def.add_node("executive_composer", executors.stage_compose_executive_brief)

    workflow_def.add_edge(START, "intent_refiner")
    workflow_def.add_edge("intent_refiner", "corpus_lookup")
    workflow_def.add_edge("corpus_lookup", "live_web_search")
    workflow_def.add_edge("live_web_search", "evidence_reconciler")
    workflow_def.add_edge("evidence_reconciler", "executive_composer")
    workflow_def.add_edge("executive_composer", END)

    return workflow_def.compile()

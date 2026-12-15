"""Typed graph state schema flowing across the five-stage multi-vendor mesh."""

from typing import TypedDict


class ResearchMeshState(TypedDict):
    """Carries inbound queries, intermediate evidence, and audit breadcrumbs across nodes."""

    user_prompt: str
    rewritten_prompt: str
    knowledge_excerpts: list[str]
    live_web_brief: str
    merged_analysis: str
    executive_brief: str
    trace_session_key: str
    audit_trail: list[str]

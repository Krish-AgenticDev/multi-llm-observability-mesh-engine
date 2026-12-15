"""Five-stage multi-vendor LangGraph execution nodes auto-traced by LangSmith."""

import os
from typing import Any

from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from observability_mesh.knowledge_retriever import CorpusSectionRetriever
from observability_mesh.mesh_state import ResearchMeshState


class MeshStageExecutors:
    """Encapsulates Groq, Gemini, Serper, and corpus retrieval clients across 5 sequential stages."""

    def __init__(self, retriever: CorpusSectionRetriever | None = None) -> None:
        self._retriever = retriever or CorpusSectionRetriever()
        self._groq_reasoner = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            api_key=os.getenv("GROQ_API_KEY"),
        )
        self._gemini_reporter = ChatOpenAI(
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            api_key=os.getenv("GEMINI_API_KEY"),
            model="gemini-2.5-flash-lite",
            temperature=0.3,
        )
        self._serper_connector = GoogleSerperAPIWrapper()

    def stage_refine_intent(self, mesh_state: ResearchMeshState) -> dict[str, Any]:
        """Stage 1: Expand and sharpen the incoming enterprise question via Groq."""
        refined = self._groq_reasoner.invoke(
            [
                SystemMessage(
                    content=(
                        "You rewrite enterprise architecture inquiries into sharp, search-optimized "
                        "technical questions. Output solely the refined question string."
                    )
                ),
                HumanMessage(content=mesh_state["user_prompt"]),
            ]
        )
        return {
            "rewritten_prompt": str(refined.content).strip(),
            "audit_trail": [*mesh_state.get("audit_trail", []), "intent_refiner"],
        }

    def stage_lookup_corpus(self, mesh_state: ResearchMeshState) -> dict[str, Any]:
        """Stage 2: Extract top-3 matching excerpts from the internal engineering manual."""
        excerpts = self._retriever.retrieve_matching_sections(
            mesh_state["rewritten_prompt"],
            max_sections=3,
        )
        return {
            "knowledge_excerpts": excerpts,
            "audit_trail": [*mesh_state.get("audit_trail", []), "corpus_lookup"],
        }

    def stage_fetch_live_web(self, mesh_state: ResearchMeshState) -> dict[str, Any]:
        """Stage 3: Supplement internal corpus context with live Google Serper search snippets."""
        try:
            serper_summary = self._serper_connector.run(mesh_state["rewritten_prompt"])
        except Exception as exc:
            serper_summary = f"[Live web search bypassed: {exc}]"
        return {
            "live_web_brief": serper_summary,
            "audit_trail": [*mesh_state.get("audit_trail", []), "live_web_search"],
        }

    def stage_reconcile_evidence(self, mesh_state: ResearchMeshState) -> dict[str, Any]:
        """Stage 4: Reconcile internal handbook excerpts and web snippets using Groq 70B."""
        merged_docs = "\n\n---\n\n".join(mesh_state["knowledge_excerpts"])
        analysis_msg = self._groq_reasoner.invoke(
            [
                SystemMessage(
                    content=(
                        "Act as a Principal AI Platform Architect. Fuse internal engineering documentation "
                        "with live external findings into an authoritative markdown briefing with explicit citations."
                    )
                ),
                HumanMessage(
                    content=(
                        f"Refined Question: {mesh_state['rewritten_prompt']}\n\n"
                        f"--- INTERNAL CORPUS ---\n{merged_docs}\n\n"
                        f"--- LIVE WEB BRIEF ---\n{mesh_state['live_web_brief']}"
                    )
                ),
            ]
        )
        return {
            "merged_analysis": str(analysis_msg.content),
            "audit_trail": [*mesh_state.get("audit_trail", []), "evidence_reconciler"],
        }

    def stage_compose_executive_brief(self, mesh_state: ResearchMeshState) -> dict[str, Any]:
        """Stage 5: Condense synthesis into a crisp <400-word executive brief using Gemini."""
        try:
            brief_msg = self._gemini_reporter.invoke(
                [
                    SystemMessage(
                        content=(
                            "Format the architectural synthesis below into an executive brief under 400 words: "
                            "lead with a single-sentence Executive Summary, followed by scannable key bullets "
                            "and concrete operational next steps."
                        )
                    ),
                    HumanMessage(content=mesh_state["merged_analysis"]),
                ]
            )
            polished_text = str(brief_msg.content)
        except Exception:
            polished_text = mesh_state["merged_analysis"]

        return {
            "executive_brief": polished_text,
            "audit_trail": [*mesh_state.get("audit_trail", []), "executive_composer"],
        }

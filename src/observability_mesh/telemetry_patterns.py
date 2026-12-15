"""Modular LangSmith instrumentation blueprints covering auto-tracing, @traceable, and metadata."""

import os
from typing import Any

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langsmith import traceable
from langsmith.run_helpers import get_current_run_tree


class LangSmithTelemetryPatterns:
    """Demonstrates progressive LangSmith instrumentation tiers for production LLM services."""

    def __init__(self, model_name: str = "llama-3.3-70b-versatile") -> None:
        load_dotenv()
        self._model_name = model_name
        self._llm = ChatGroq(
            model=model_name,
            temperature=0.3,
            api_key=os.getenv("GROQ_API_KEY"),
        )

    def run_zero_code_autotraced_call(self, question: str) -> str:
        """Trace a direct LangChain invocation automatically via `LANGSMITH_TRACING=true`."""
        reply = self._llm.invoke(question)
        return str(reply.content)

    @traceable(name="enterprise.custom_pipeline_span", run_type="chain")
    def run_nested_traceable_chain(
        self,
        topic: str,
        tenant_id: str,
        environment: str = "staging",
    ) -> dict[str, Any]:
        """Attach tenant attribution tags/metadata onto an active LangSmith run tree."""
        active_tree = get_current_run_tree()
        if active_tree is not None:
            active_tree.add_tags(["enterprise-mesh", environment])
            active_tree.add_metadata(
                {
                    "tenant_id": tenant_id,
                    "deployment_tier": environment,
                    "model_id": self._model_name,
                }
            )

        prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "Summarize architectural controls concisely for executive engineering review."),
                ("human", "Explain production guardrails for: {topic}"),
            ]
        )
        chain = prompt_template | self._llm | StrOutputParser()
        summary_text = str(chain.invoke({"topic": topic}))
        return {
            "topic": topic,
            "tenant_id": tenant_id,
            "summary": summary_text,
        }


if __name__ == "__main__":
    suite = LangSmithTelemetryPatterns()
    print(suite.run_zero_code_autotraced_call("Summarize LangSmith run trees in two sentences."))

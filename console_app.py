"""Streamlit interactive workspace for the Multi-LLM Observability Mesh Engine."""

import uuid

from dotenv import load_dotenv
import streamlit as st

load_dotenv()


@st.cache_resource
def _load_compiled_mesh():
    from observability_mesh.mesh_topology import construct_observability_mesh

    return construct_observability_mesh()


compiled_mesh = _load_compiled_mesh()

st.set_page_config(page_title="Multi-LLM Observability Mesh", layout="wide")
st.title("Multi-LLM Observability Mesh Engine")
st.caption("LangGraph Sequential Synthesis · LangSmith Run Trees · Groq · Gemini · Serper")

with st.sidebar:
    st.header("Trace Context")
    if "trace_session_key" not in st.session_state:
        st.session_state.trace_session_key = str(uuid.uuid4())[:8]
    st.code(st.session_state.trace_session_key)

    st.divider()
    st.subheader("Five-Stage Mesh Topology")
    st.markdown(
        "1. **Intent Refiner** — clarifies query via Groq\n"
        "2. **Corpus Lookup** — retrieves enterprise handbook sections\n"
        "3. **Live Web Search** — enriches via Google Serper\n"
        "4. **Evidence Reconciler** — fuses sources via Groq 70B\n"
        "5. **Executive Composer** — distills brief via Gemini"
    )

    st.divider()
    st.subheader("Sample Enterprise Queries")
    st.markdown(
        "_How do AI gateways isolate vendor failover from app code?_  \n"
        "_What controls mitigate indirect prompt injection in RAG?_  \n"
        "_How does LangSmith track per-tenant token costs?_  \n"
        "_What is the role of semantic caching in inference FinOps?_"
    )
    st.divider()
    st.link_button("Open LangSmith Control Plane", "https://smith.langchain.com")

if "mesh_history" not in st.session_state:
    st.session_state.mesh_history = []

for record in st.session_state.mesh_history:
    with st.chat_message(record["speaker"]):
        st.markdown(record["body"])
        if record.get("telemetry"):
            with st.expander("Execution Audit Metadata"):
                st.json(record["telemetry"])

if inbound_query := st.chat_input("Ask an enterprise LLM architecture or governance question..."):
    st.session_state.mesh_history.append({"speaker": "user", "body": inbound_query})
    with st.chat_message("user"):
        st.markdown(inbound_query)

    with st.chat_message("assistant"):
        with st.spinner("Executing five-stage mesh (streaming trace to LangSmith)..."):
            graph_outcome = compiled_mesh.invoke(
                {
                    "user_prompt": inbound_query,
                    "rewritten_prompt": "",
                    "knowledge_excerpts": [],
                    "live_web_brief": "",
                    "merged_analysis": "",
                    "executive_brief": "",
                    "trace_session_key": st.session_state.trace_session_key,
                    "audit_trail": [],
                }
            )

        rendered_brief = graph_outcome["executive_brief"]
        st.markdown(rendered_brief)

        audit_meta = {
            "rewritten_prompt": graph_outcome["rewritten_prompt"],
            "stage_sequence": " → ".join(graph_outcome["audit_trail"]),
            "corpus_excerpts_matched": len(graph_outcome["knowledge_excerpts"]),
            "trace_session_key": graph_outcome["trace_session_key"],
        }
        with st.expander("Execution Audit Metadata"):
            st.json(audit_meta)

    st.session_state.mesh_history.append(
        {
            "speaker": "assistant",
            "body": rendered_brief,
            "telemetry": audit_meta,
        }
    )

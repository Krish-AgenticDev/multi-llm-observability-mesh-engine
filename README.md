# Multi-LLM Observability Mesh Engine

An enterprise-structured **Multi-Vendor LangGraph Intelligence Mesh & Distributed Telemetry Platform** uniting heterogeneous LLM execution (**Groq Llama 3.3 70B** reasoning + **Google Gemini 2.5 Flash Lite** formatting), dual-source grounding (local engineering handbook + live **Google Serper** web intelligence), zero-code **LangSmith** Run-Tree observability, and **LangGraph Server Studio** operability.

---

## Executive Summary: Why Multi-LLM Telemetry Governance Matters

Enterprise generative AI initiatives routinely stall between prototype and production due to four systemic visibility failures:

- **Invisible Failure Modes**: Unmonitored chains obscure whether accuracy dropped because of vague user intent, missing knowledge passages, stale web context, or LLM hallucination.
- **Single-Vendor Coupling**: Relying on one inference endpoint ties system latency, throughput ceilings, and unit economics to a single provider.
- **Unattributed Token Spend**: Without tenant tags, session identifiers, and node-level latency metrics, platform teams cannot optimize p95 bottlenecks or allocate departmental AI costs.
- **Brittle Formatting Pipelines**: Monolithic prompts asked to perform deep synthesis *and* concise executive formatting often degrade instruction adherence.

**`multi-llm-observability-mesh-engine`** addresses these production challenges by separating reasoning, retrieval, enrichment, synthesis, and formatting into a **five-stage observable graph** governed transparently by **LangSmith** trace trees.

---

## End-to-End Orchestration & Telemetry Topology

```mermaid
flowchart LR
    Caller(["Enterprise User / Analyst<br/>or LangGraph Studio"]) --> Console["Streamlit Console / LangGraph Runtime<br/>(console_app.py · langgraph_mesh.json)"]

    subgraph Mesh["Five-Stage Observable Graph (ResearchMeshState)"]
        direction TB
        S1["1. intent_refiner<br/>Groq Llama 3.3 70B"]
        S2["2. corpus_lookup<br/>CorpusSectionRetriever"]
        S3["3. live_web_search<br/>GoogleSerperAPIWrapper"]
        S4["4. evidence_reconciler<br/>Groq Llama 3.3 70B"]
        S5["5. executive_composer<br/>Gemini 2.5 Flash Lite"]
        S1 --> S2 --> S3 --> S4 --> S5
    end

    Console --> Mesh
    Mesh --> Response["Executive Brief + Audit Trail Metadata"]

    subgraph Telemetry["Zero-Code + Explicit Control Plane"]
        Env["LANGSMITH_TRACING=true<br/>LANGSMITH_API_KEY + LANGSMITH_PROJECT"]
        Tree["Hierarchical Run Trees<br/>Prompts · Tokens · Latency · Cost"]
        Tags["@traceable Spans + get_current_run_tree()<br/>tenant_id · deployment_tier · model_id"]
    end

    Env -.->|"Auto-Patches LangChain & LangGraph"| Mesh
    Mesh -.-> Tree
    Tags -.-> Tree
    S5 -.->|"Fallback to merged_analysis if Gemini unavailable"| Response
```

---

## Hierarchical Trace Lineage

Every invocation of `construct_observability_mesh()` or [`LangSmithTelemetryPatterns.run_nested_traceable_chain()`](src/observability_mesh/telemetry_patterns.py) automatically emits a structured parent-child execution tree inside **LangSmith**:

```mermaid
sequenceDiagram
    participant Client as Console / Studio Client
    participant Graph as StateGraph Parent Run
    participant Groq as ChatGroq (70B Reasoner)
    participant Local as CorpusSectionRetriever
    participant Web as Google Serper API
    participant Gemini as Gemini 2.5 Flash Lite

    Client->>Graph: invoke(user_prompt, trace_session_key)
    Graph->>Groq: Stage 1: intent_refiner
    Groq-->>Graph: rewritten_prompt
    Graph->>Local: Stage 2: corpus_lookup (top_k=3)
    Local-->>Graph: knowledge_excerpts
    Graph->>Web: Stage 3: live_web_search
    Web-->>Graph: live_web_brief (or graceful error note)
    Graph->>Groq: Stage 4: evidence_reconciler
    Groq-->>Graph: merged_analysis (with citations)
    Graph->>Gemini: Stage 5: executive_composer (under 400 words)
    Gemini-->>Graph: executive_brief + audit_trail
    Graph-->>Client: Structured Report + Audit Metadata
```

---

## Stage Specialization & Failure Isolation Matrix

| Node ID | Provider / Module | State Inputs → Outputs | Resilience & Governance Behavior |
| --- | --- | --- | --- |
| **`intent_refiner`** | `ChatGroq` (`llama-3.3-70b-versatile`) | `user_prompt` → `rewritten_prompt` | Sharpens ambiguous business queries into search-ready technical prompts |
| **`corpus_lookup`** | [`CorpusSectionRetriever`](src/observability_mesh/knowledge_retriever.py) | `rewritten_prompt` → `knowledge_excerpts` | Ranks enterprise manual paragraphs by token overlap with zero vector DB overhead |
| **`live_web_search`** | `GoogleSerperAPIWrapper` | `rewritten_prompt` → `live_web_brief` | Captures current web context; catches network/quota errors gracefully without aborting |
| **`evidence_reconciler`** | `ChatGroq` (`llama-3.3-70b-versatile`) | `knowledge_excerpts` + `live_web_brief` → `merged_analysis` | Fuses internal policies and external developments into cited analysis |
| **`executive_composer`** | `ChatOpenAI` → Gemini (`gemini-2.5-flash-lite`) | `merged_analysis` → `executive_brief` | Distills synthesis under 400 words; falls back cleanly to `merged_analysis` on failure |

---

## Enterprise Telemetry & FinOps Instrumentation

[`telemetry_patterns.py`](src/observability_mesh/telemetry_patterns.py) pairs zero-code SDK patching with explicit attribution patterns:

| Telemetry Pattern | Mechanism | Enterprise Outcome |
| --- | --- | --- |
| **Zero-Code Auto-Tracing** | `LANGSMITH_TRACING=true` env configuration | Automatically logs prompts, completions, latency, and model IDs across all LangChain/LangGraph components |
| **Custom Span Hierarchy** | `@traceable(name="enterprise.custom_pipeline_span", run_type="chain")` | Wraps plain Python functions alongside LangChain LCEL chains inside one unified trace tree |
| **Tenant & Tier Attribution** | `get_current_run_tree().add_tags()` & `.add_metadata()` | Attaches `tenant_id`, `deployment_tier`, and `model_id` for chargeback and regression comparisons |
| **Session Lineage UI** | `ResearchMeshState["audit_trail"]` + `trace_session_key` | Surfaces executed stages, matched excerpt count, and refined query directly in [`console_app.py`](console_app.py) |

---

## Repository Blueprint

| Artifact | Purpose |
| --- | --- |
| [`console_app.py`](console_app.py) | Streamlit executive workspace streaming graph steps, rewritten prompts, and session trace IDs |
| [`langgraph_mesh.json`](langgraph_mesh.json) | LangGraph Server / Studio deployment manifest exposing `observability_research_mesh` |
| [`src/observability_mesh/studio_entrypoint.py`](src/observability_mesh/studio_entrypoint.py) | Exports compiled `mesh_runtime` for LangGraph CLI hosting |
| [`src/observability_mesh/mesh_state.py`](src/observability_mesh/mesh_state.py) | `ResearchMeshState` TypedDict defining all typed state payloads and `audit_trail` |
| [`src/observability_mesh/mesh_stages.py`](src/observability_mesh/mesh_stages.py) | `MeshStageExecutors` encapsulating Groq, Gemini, Serper, and corpus lookup nodes |
| [`src/observability_mesh/mesh_topology.py`](src/observability_mesh/mesh_topology.py) | `construct_observability_mesh()` building the sequential 5-node workflow |
| [`src/observability_mesh/knowledge_retriever.py`](src/observability_mesh/knowledge_retriever.py) | `CorpusSectionRetriever` indexing the local architecture handbook |
| [`src/observability_mesh/telemetry_patterns.py`](src/observability_mesh/telemetry_patterns.py) | `LangSmithTelemetryPatterns` demonstrating auto-tracing and `@traceable` metadata tagging |
| [`knowledge_base/enterprise_ai_architecture_manual.txt`](knowledge_base/enterprise_ai_architecture_manual.txt) | Curated reference manual on AI gateways, OWASP guardrails, hybrid RAG, and EvalOps |
| [`architecture_docs/`](architecture_docs/01-langsmith-auto-tracing.md) | Deep dives on auto-tracing ([01](architecture_docs/01-langsmith-auto-tracing.md)), custom spans ([02](architecture_docs/02-run-trees-and-custom-spans.md)), and synthesis mesh ([03](architecture_docs/03-multi-vendor-synthesis-mesh.md)) |

---

## Deployment & Execution Quickstart

```bash
# 1. Create virtual environment and install pinned runtime packages
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r mesh-deps.txt

# 2. Configure LangSmith control plane & multi-provider API credentials
cp .env.template .env
# Populate LANGSMITH_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, and SERPER_API_KEY

# 3A. Run the interactive Streamlit Executive Console
streamlit run console_app.py

# 3B. Or launch directly inside LangGraph Studio / API Server
langgraph dev --config langgraph_mesh.json

# 3C. Run standalone LangSmith auto-trace & metadata verification
python -m observability_mesh.telemetry_patterns
```

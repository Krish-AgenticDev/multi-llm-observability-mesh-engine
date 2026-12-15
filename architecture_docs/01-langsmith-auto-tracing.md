# 01 — Zero-Code LangSmith Auto-Tracing

Setting three environment variables patches all LangChain model clients and LangGraph node transitions at import time without invasive boilerplate:

- `LANGSMITH_TRACING=true`: Enables global Run Tree telemetry capture.
- `LANGSMITH_API_KEY=...`: Authenticates trace ingestion against LangSmith control planes.
- `LANGSMITH_PROJECT=enterprise-observability-mesh`: Segregates traces across staging, QA, and production workspaces.

Every `StateGraph` invocation in [`construct_observability_mesh()`](../src/observability_mesh/mesh_topology.py) automatically emits a parent `chain` trace containing individual child `llm` and node runs.

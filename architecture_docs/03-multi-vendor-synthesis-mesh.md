# 03 — Heterogeneous Multi-Vendor Synthesis Mesh

[`MeshStageExecutors`](../src/observability_mesh/mesh_stages.py) demonstrates provider specialization inside a single deterministic LangGraph chain:

1. **High-Reasoning Reconciliation (`Groq Llama 3.3 70B`)**: Handles query refinement and dense cross-source reasoning (`stage_refine_intent`, `stage_reconcile_evidence`).
2. **Low-Cost Executive Formatting (`Gemini 2.5 Flash Lite` via OpenAI-compatible base URL)**: Formats long markdown drafts into crisp `<400`-word executive summaries while falling back automatically to raw synthesis on upstream transient failures.
3. **Dual Grounding Sources**: Combines local manual lookup (`CorpusSectionRetriever`) with live external verification (`GoogleSerperAPIWrapper`).

# 02 — Run Trees & Custom `@traceable` Governance Spans

Non-LangChain Python helpers can join the active telemetry hierarchy via the `@traceable` decorator and `get_current_run_tree()`:

- [`LangSmithTelemetryPatterns.run_nested_traceable_chain()`](../src/observability_mesh/telemetry_patterns.py) attaches `tenant_id`, `deployment_tier`, and `model_id` directly to the active trace context.
- Enriched metadata enables FinOps cost rollups by tenant, workflow tag filtering (`enterprise-mesh`), and regression diffing across model releases inside LangSmith.

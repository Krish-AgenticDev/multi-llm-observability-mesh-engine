"""LangGraph CLI / Studio entrypoint exposing `mesh_runtime` referenced in `langgraph_mesh.json`."""

from observability_mesh.mesh_topology import construct_observability_mesh

mesh_runtime = construct_observability_mesh()

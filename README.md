<p align="center">
  <img src="https://raw.githubusercontent.com/aurekai/aurekai/main/assets/aurekai-logo.svg" alt="Aurekai" width="520" />
</p>

# `aurekai-langchain` · v0.8.0-alpha.5

Official LangChain integration for Aurekai — 20 tools across 9 capability families + MCP bridge agent.

## Toolkit

```python
from scripts.aurekai_toolkit import get_toolkit, AUREKAI_TOOLS

tools = get_toolkit()  # 20 LangChain tools
```

### Tool families

| Family | Tools |
|---|---|
| `runtime` | `aurekai_runtime_capabilities`, `aurekai_runtime_status`, `aurekai_doctor`, `aurekai_verify_manifest`, `aurekai_run_recipe` |
| `memory` | `aurekai_semantic_search`, `aurekai_vec_search`, `aurekai_model_memory_lookup`, `aurekai_cache_lookup`, `aurekai_embed` |
| `proof` | `aurekai_inspect_artifact`, `aurekai_export_proof_bundle`, `aurekai_proof_graph_lineage` |
| `intake` | `aurekai_intake_transcribe`, `aurekai_intake_ingest` |
| `reason` | `aurekai_reason_start`, `aurekai_reason_branch` |
| `publish` | `aurekai_publish_brief`, `aurekai_publish_deliverable` |
| `substrate` | `aurekai_capability_registry` |

## MCP Bridge Agent

Route all 48 Aurekai tools via the `@aurekai/mcp` Streamable HTTP server:

```bash
python examples/mcp_bridge_agent.py "search for proofs related to model compression"
```

The bridge:
1. Starts `@aurekai/mcp` as a subprocess on a local port
2. Fetches the full `tools/list` (48 tools)
3. Wraps each MCP tool as a `StructuredTool`
4. Builds a LangGraph ReAct agent with all 48 tools bound

## Quick Start

```bash
pip install -r requirements.txt
# Toolkit (akai CLI required)
python examples/toolnode_pipeline.py
# MCP bridge (node + npx required)
OPENAI_API_KEY=sk-... python examples/mcp_bridge_agent.py "run doctor-deep"
```

## Layout

```
scripts/
  aurekai_toolkit.py      20 LangChain tools (9 families, akai CLI)
examples/
  doctor_deep_chain.py    Simple single-tool chain
  toolnode_pipeline.py    Multi-tool ToolNode pipeline
  mcp_bridge_agent.py     ReAct agent via @aurekai/mcp (48 tools)
```

- requirements.txt

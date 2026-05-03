"""
Aurekai LangChain Toolkit — all 9 capability families as LangChain tools.
Wraps the akai CLI. Tools map 1:1 to the canonical @aurekai/llm-integrations schema.
"""
from __future__ import annotations

import json
import subprocess
from typing import Any

from langchain_core.tools import tool


def _run_akai(args: list[str], timeout: int = 60) -> dict[str, Any]:
    cmd = ["akai"] + args + ["--json"]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    try:
        return json.loads(proc.stdout)
    except Exception:
        return {"exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


# ── runtime ──────────────────────────────────────────────────────────────────

@tool
def aurekai_runtime_capabilities(format: str = "json") -> str:
    """List all Aurekai capability families, commands, and packs. [family:runtime]"""
    return json.dumps(_run_akai(["capabilities", "--format", format]))


@tool
def aurekai_runtime_status(deep: bool = False) -> str:
    """Return Aurekai runtime readiness: API health, binary versions, queue state. [family:runtime]"""
    args = ["status"]
    if deep:
        args.append("--deep")
    return json.dumps(_run_akai(args))


@tool
def aurekai_doctor(deep: bool = True) -> str:
    """Run Aurekai runtime diagnostics. Returns pass/fail per component. [family:runtime]"""
    args = ["doctor"]
    if deep:
        args.append("--deep")
    return json.dumps(_run_akai(args))


@tool
def aurekai_verify_manifest(manifest_path: str = "artifact.json") -> str:
    """Verify an Aurekai manifest file: schema validity, command bindings, proof references. [family:runtime]"""
    return json.dumps(_run_akai(["verify", "--manifest", manifest_path]))


@tool
def aurekai_run_recipe(recipe: str, dry_run: bool = False) -> str:
    """Execute a named Aurekai recipe. Returns output artifact ids and proof bundle. [family:runtime]"""
    args = ["recipe", "run", recipe]
    if dry_run:
        args.append("--dry-run")
    return json.dumps(_run_akai(args))


# ── memory ────────────────────────────────────────────────────────────────────

@tool
def aurekai_semantic_search(query: str, top_k: int = 10, namespace: str = "default") -> str:
    """Semantic search across all Aurekai artifacts, proofs, and memory entries. [family:memory]"""
    return json.dumps(_run_akai([
        "search", "--query", query, "--top-k", str(top_k), "--namespace", namespace
    ]))


@tool
def aurekai_vec_search(query: str, top_k: int = 10, min_score: float = 0.7) -> str:
    """Semantic vector search over the Aurekai artifact and memory store. [family:memory]"""
    return json.dumps(_run_akai([
        "vec", "search", "--query", query, "--top-k", str(top_k), "--min-score", str(min_score)
    ]))


@tool
def aurekai_model_memory_lookup(model_id: str) -> str:
    """Look up model memory: FPQ state, KV cache ancestry, quantization metadata. [family:memory]"""
    return json.dumps(_run_akai(["memory", "model", model_id]))


@tool
def aurekai_cache_lookup(key: str, namespace: str = "default") -> str:
    """Look up a semantic cache entry by key hash or natural language query. [family:memory]"""
    return json.dumps(_run_akai(["cache", "get", "--key", key, "--namespace", namespace]))


@tool
def aurekai_embed(text: str, model: str = "default", store: bool = False) -> str:
    """Embed a text string and optionally store it in the vector store. [family:memory]"""
    args = ["embed", "--text", text, "--model", model]
    if store:
        args.append("--store")
    return json.dumps(_run_akai(args))


# ── proof ─────────────────────────────────────────────────────────────────────

@tool
def aurekai_inspect_artifact(artifact_id: str) -> str:
    """Inspect an artifact: metadata, proof status, lineage summary, and format. [family:proof]"""
    return json.dumps(_run_akai(["artifact", "inspect", artifact_id]))


@tool
def aurekai_export_proof_bundle(artifact_id: str, format: str = "json") -> str:
    """Export a portable proof bundle for an artifact id. [family:proof]"""
    return json.dumps(_run_akai(["proof", "export", "--artifact", artifact_id, "--format", format]))


@tool
def aurekai_proof_graph_lineage(node_id: str, depth: int = 3) -> str:
    """Retrieve the Merkle-rooted artifact lineage graph for a workflow node or artifact id. [family:proof]"""
    return json.dumps(_run_akai(["proof", "lineage", node_id, "--depth", str(depth)]))


# ── intake ────────────────────────────────────────────────────────────────────

@tool
def aurekai_intake_transcribe(audio_path: str, language: str = "en", output_format: str = "json") -> str:
    """Transcribe an audio file to text using local AI with speaker labels. [family:intake]"""
    return json.dumps(_run_akai([
        "transcribe", audio_path, "--language", language, "--output-format", output_format
    ], timeout=300))


@tool
def aurekai_intake_ingest(file_path: str) -> str:
    """Ingest a file into the artifact store, normalizing format and computing content hash. [family:intake]"""
    return json.dumps(_run_akai(["ingest", file_path]))


# ── reason ────────────────────────────────────────────────────────────────────

@tool
def aurekai_reason_start(context: str, model: str = "default") -> str:
    """Start a new reasoning session with an initial context. Returns session_id. [family:reason]"""
    return json.dumps(_run_akai(["reason", "start", "--context", context, "--model", model]))


@tool
def aurekai_reason_branch(session_id: str, hypothesis: str) -> str:
    """Create a reasoning branch from an existing session to explore an alternative hypothesis. [family:reason]"""
    return json.dumps(_run_akai(["reason", "branch", session_id, "--hypothesis", hypothesis]))


# ── publish ───────────────────────────────────────────────────────────────────

@tool
def aurekai_publish_brief(input_text: str, format: str = "markdown") -> str:
    """Generate a structured client brief from text input. [family:publish]"""
    return json.dumps(_run_akai(["brief", "--input", input_text, "--format", format]))


@tool
def aurekai_publish_deliverable(artifacts: str, format: str = "pdf", include_proof: bool = True) -> str:
    """Pack and produce a client deliverable from artifact ids (comma-separated). [family:publish]"""
    args = ["deliverable", "--artifacts", artifacts, "--format", format]
    if include_proof:
        args.append("--include-proof")
    return json.dumps(_run_akai(args))


# ── substrate ─────────────────────────────────────────────────────────────────

@tool
def aurekai_capability_registry(family: str = "", search: str = "") -> str:
    """Query the live Aurekai capability registry for family, command, and pack information. [family:substrate]"""
    args = ["registry"]
    if family:
        args += ["--family", family]
    if search:
        args += ["--search", search]
    return json.dumps(_run_akai(args))


# ── Toolkit bundle ─────────────────────────────────────────────────────────────

AUREKAI_TOOLS = [
    aurekai_runtime_capabilities,
    aurekai_runtime_status,
    aurekai_doctor,
    aurekai_verify_manifest,
    aurekai_run_recipe,
    aurekai_semantic_search,
    aurekai_vec_search,
    aurekai_model_memory_lookup,
    aurekai_cache_lookup,
    aurekai_embed,
    aurekai_inspect_artifact,
    aurekai_export_proof_bundle,
    aurekai_proof_graph_lineage,
    aurekai_intake_transcribe,
    aurekai_intake_ingest,
    aurekai_reason_start,
    aurekai_reason_branch,
    aurekai_publish_brief,
    aurekai_publish_deliverable,
    aurekai_capability_registry,
]


def get_toolkit() -> list:
    """Return the full Aurekai LangChain toolkit (20 tools across 9 capability families)."""
    return AUREKAI_TOOLS

#!/usr/bin/env python3
"""Aurekai manifest-verify via LangChain tool."""
import json
import subprocess
from langchain_core.tools import tool


@tool
def aurekai_manifest_verify(manifest_path: str = "artifact.json") -> str:
    """Verify an Aurekai manifest against the deploy schema."""
    out = subprocess.run(
        ["akai", "verify", "--manifest", manifest_path, "--json"],
        capture_output=True, text=True
    )
    return out.stdout + out.stderr


if __name__ == "__main__":
    result = aurekai_manifest_verify.invoke({"manifest_path": "artifact.json"})
    print(result)

#!/usr/bin/env python3
"""Aurekai release-gate check via LangChain tool."""
import subprocess
from langchain_core.tools import tool


@tool
def aurekai_release_gate(version: str = "0.8.0-alpha.4") -> str:
    """Run the release gate check for the given version."""
    out = subprocess.run(
        ["akai", "release", "gate", "--version", version, "--json"],
        capture_output=True, text=True
    )
    return out.stdout + out.stderr


if __name__ == "__main__":
    result = aurekai_release_gate.invoke({"version": "0.8.0-alpha.4"})
    print(result)

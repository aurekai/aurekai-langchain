#!/usr/bin/env python3
"""Aurekai model-memory-pack via LangChain tool."""
import subprocess
from langchain_core.tools import tool


@tool
def aurekai_model_memory_pack(tag: str = "latest") -> str:
    """Pack model memory artifacts for the given tag."""
    out = subprocess.run(
        ["akai", "pack", "--tag", tag, "--json"],
        capture_output=True, text=True
    )
    return out.stdout + out.stderr


if __name__ == "__main__":
    result = aurekai_model_memory_pack.invoke({"tag": "latest"})
    print(result)

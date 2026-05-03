#!/usr/bin/env python3
"""Aurekai semantic-cache-bench via LangChain tool."""
import subprocess
from langchain_core.tools import tool


@tool
def aurekai_semantic_cache_bench(queries: int = 100) -> str:
    """Benchmark the Aurekai semantic cache with the given number of queries."""
    out = subprocess.run(
        ["akai", "cache", "bench", "--queries", str(queries), "--json"],
        capture_output=True, text=True
    )
    return out.stdout + out.stderr


if __name__ == "__main__":
    result = aurekai_semantic_cache_bench.invoke({"queries": 100})
    print(result)

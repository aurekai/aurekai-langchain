#!/usr/bin/env python3
"""Aurekai doctor-deep via LangChain tool."""
import json
import subprocess
from langchain_core.tools import tool


@tool
def aurekai_doctor_deep() -> str:
    """Run Aurekai doctor --deep and return structured diagnostics."""
    out = subprocess.run(
        ["akai", "doctor", "--deep", "--json"],
        capture_output=True, text=True
    )
    return out.stdout + out.stderr


if __name__ == "__main__":
    result = aurekai_doctor_deep.invoke({})
    print(result)

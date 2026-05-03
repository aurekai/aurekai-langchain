#!/usr/bin/env python3
"""
Example: compose multiple Aurekai tools into a LangChain ToolNode pipeline.
"""
from langchain_core.messages import HumanMessage
from scripts.doctor_deep import aurekai_doctor_deep
from scripts.manifest_verify import aurekai_manifest_verify
from scripts.release_gate import aurekai_release_gate

tools = [aurekai_doctor_deep, aurekai_manifest_verify, aurekai_release_gate]

if __name__ == "__main__":
    for t in tools:
        print(f"Tool: {t.name} — {t.description}")

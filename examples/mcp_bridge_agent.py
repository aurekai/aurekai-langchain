"""
Aurekai MCP Bridge Agent — LangChain agent that routes tool calls through @aurekai/mcp.

This agent starts the Aurekai MCP server as a subprocess and uses the MCP client
to bind all 48 Aurekai tools via the Streamable HTTP transport.

Usage:
  python examples/mcp_bridge_agent.py "search for proofs related to model compression"
"""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import time
from typing import Any

try:
    import httpx
    from langchain_core.messages import HumanMessage
    from langchain_openai import ChatOpenAI
    from langgraph.prebuilt import create_react_agent
    from langchain_core.tools import StructuredTool
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("pip install langchain langchain-openai langgraph httpx")
    sys.exit(1)


MCP_PORT = int(os.environ.get("AKAI_MCP_HTTP_PORT", "3001"))
MCP_BASE_URL = f"http://localhost:{MCP_PORT}/mcp"
MCP_PACKAGE = "@aurekai/mcp"


def start_mcp_server() -> subprocess.Popen:
    """Start @aurekai/mcp as a background subprocess."""
    env = {**os.environ, "AKAI_MCP_HTTP_PORT": str(MCP_PORT)}
    proc = subprocess.Popen(
        ["npx", "-y", MCP_PACKAGE],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    # Wait for the server to come up
    for _ in range(20):
        time.sleep(0.5)
        try:
            resp = httpx.post(
                MCP_BASE_URL,
                json={"jsonrpc": "2.0", "method": "initialize", "id": 1,
                      "params": {"protocolVersion": "2024-11-05",
                                 "capabilities": {},
                                 "clientInfo": {"name": "langchain-bridge", "version": "1.0"}}},
                timeout=2.0,
            )
            if resp.status_code == 200:
                print(f"MCP server ready on port {MCP_PORT}")
                return proc
        except Exception:
            pass
    raise RuntimeError("MCP server did not start in time")


def list_mcp_tools() -> list[dict[str, Any]]:
    resp = httpx.post(
        MCP_BASE_URL,
        json={"jsonrpc": "2.0", "method": "tools/list", "id": 2, "params": {}},
        timeout=10.0,
    )
    resp.raise_for_status()
    return resp.json().get("result", {}).get("tools", [])


def call_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> str:
    resp = httpx.post(
        MCP_BASE_URL,
        json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": 3,
            "params": {"name": tool_name, "arguments": arguments},
        },
        timeout=60.0,
    )
    resp.raise_for_status()
    result = resp.json().get("result", {})
    content = result.get("content", [])
    texts = [c.get("text", "") for c in content if c.get("type") == "text"]
    return "\n".join(texts) or json.dumps(result)


def mcp_tool_to_langchain(mcp_tool: dict[str, Any]) -> StructuredTool:
    """Convert an MCP tool descriptor to a LangChain StructuredTool."""
    name = mcp_tool["name"].replace(".", "_")
    description = mcp_tool.get("description", "")
    input_schema = mcp_tool.get("inputSchema", {"type": "object", "properties": {}})
    original_name = mcp_tool["name"]

    def _fn(**kwargs) -> str:
        return call_mcp_tool(original_name, kwargs)

    return StructuredTool.from_function(
        func=_fn,
        name=name,
        description=f"{description} [mcp:{original_name}]",
        args_schema=None,
        infer_schema=False,
    )


def build_mcp_agent(model_name: str = "gpt-4o-mini"):
    """Build a ReAct agent with all Aurekai MCP tools."""
    mcp_proc = start_mcp_server()
    raw_tools = list_mcp_tools()
    print(f"Bound {len(raw_tools)} Aurekai tools from MCP server")

    lc_tools = [mcp_tool_to_langchain(t) for t in raw_tools]
    llm = ChatOpenAI(model=model_name, temperature=0)
    agent = create_react_agent(llm, lc_tools)
    return agent, mcp_proc


async def run_query(query: str, model_name: str = "gpt-4o-mini"):
    agent, mcp_proc = build_mcp_agent(model_name)
    try:
        result = await agent.ainvoke({"messages": [HumanMessage(content=query)]})
        messages = result.get("messages", [])
        if messages:
            print("\nAgent response:")
            print(messages[-1].content)
        return result
    finally:
        mcp_proc.terminate()


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "Run doctor-deep and report the runtime status."
    asyncio.run(run_query(query))

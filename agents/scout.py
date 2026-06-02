import asyncio
import sys
from pathlib import Path

from protocol.mcp_client import mcp_client

SERVERS_DIR = Path(__file__).resolve().parent.parent / "mcp-servers"


async def gather_signals(topic: str, city: str) -> dict:
    """Connect to all MCP servers in parallel and collect data for the brief."""
    results: dict[str, str] = {}

    async def fetch(name: str, tool: str, kwargs: dict):
        server_script = str(SERVERS_DIR / f"{name}_server.py")
        try:
            async with mcp_client(sys.executable, [server_script]) as session:
                result = await session.call_tool(tool, kwargs)
                results[name] = result.content[0].text
        except Exception as e:
            results[name] = f"Error: {e}"

    await asyncio.gather(
        fetch("news", "get_news", {"topic": topic}),
        fetch("weather", "get_weather", {"city": city}),
        fetch("financial", "get_market_overview", {}),
        fetch("image", "search_image", {"query": topic}),
    )
    return results

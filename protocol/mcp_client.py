from contextlib import asynccontextmanager
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp import ClientSession


@asynccontextmanager
async def mcp_client(command: str, args: list[str]):
    """Connect to an MCP server over stdio and yield an initialized ClientSession.

    Usage:
        async with mcp_client("python", ["server.py"]) as session:
            result = await session.call_tool("tool_name", {"param": "value"})
    """
    params = StdioServerParameters(command=command, args=args)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session

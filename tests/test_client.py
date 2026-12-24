import pytest
pytest.importorskip("mcp")
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("TOOLS:", [t.name for t in tools.tools])
            result = await session.call_tool(
                "search_jobs", {"keyword": "intern", "days": 30, "limit": 3}
            )
            print(result.content[0].text)


asyncio.run(main())
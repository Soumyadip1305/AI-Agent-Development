from fastmcp import Client
from fastmcp.client.transports import StdioTransport
import sys

async def connect():
    transport = StdioTransport(
        command=sys.executable,
        args=["mcp_server.py"]
    )

    client = Client(transport)

    await client.__aenter__()

    print("Connected to MCP Server.")

    return client


async def disconnect(client):
    """Disconnect from the MCP server."""

    await client.__aexit__(
        None,
        None,
        None
    )


async def execute_tool(client, tool_name, argument=None):
    """Execute a tool."""

    if argument is None:
        argument = {}

    result = await client.call_tool(
        tool_name,
        argument
    )

    return result


async def discover_tools(client):
    """
    Retrieve all tools from the MCP Server.
    """
    tools = await client.list_tools()
    return tools
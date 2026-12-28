from fastmcp import Client
from pathlib import Path


# Get the directory containing this file
CURRENT_DIR = Path(__file__).resolve().parent

# Locate MCP server
SERVER_PATH = CURRENT_DIR / "server.py"


async def connect():
    """Connect to the MCP Server."""

    client = Client(SERVER_PATH)

    await client.__aenter__()

    print("Connected to MCP Server.")

    return client


async def disconnect(client):
    """Close the MCP connection."""

    await client.__aexit__(None, None, None)


async def discover_tools(client):
    """Retrieve all available tools."""

    tools = await client.list_tools()

    return tools


async def execute_tool(client, tool_name, arguments=None):
    """Execute an MCP tool."""

    if arguments is None:
        arguments = {}

    result = await client.call_tool(
        tool_name,
        arguments
    )

    return result
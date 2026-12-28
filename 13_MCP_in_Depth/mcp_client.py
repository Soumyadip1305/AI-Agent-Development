import sys
from pathlib import Path
from fastmcp import Client
from fastmcp.client.transports import StdioTransport


async def connect(server):

    # HTTP server
    if server.startswith("http://") or server.startswith("https://"):

        client = Client(server)

    # STDIO server
    else:

        server_path = Path(__file__).parent / server

        transport = StdioTransport(
            command=sys.executable,
            args=[str(server_path)]
        )

        client = Client(transport)

    await client.__aenter__()

    return client


async def disconnect(client):

    await client.__aexit__(None, None, None)


async def discover_tools(client):

    return await client.list_tools()


async def execute_tool(client, tool_name, arguments=None):

    if arguments is None:
        arguments = {}

    return await client.call_tool(tool_name, arguments)

import sys
import asyncio
from pathlib import Path

# Get project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add project root to Python import path
sys.path.insert(0, str(PROJECT_ROOT))

# Import required functions
from mcp_client import connect, discover_tools, disconnect
from task_planner import decompose_task, parse_action
from executor import execute_action
from loop import run_agent_loop
from planner import planner
from answer import format_answer


async def main():

    client = await connect()

    try:
        # Discover available tools
        tools = await discover_tools(client)

        print("Available Tools:", [tool.name for tool in tools])

        # Get user request
        user_request = input("Enter your Query: ")

        # Run autonomous agent
        state = await run_agent_loop(
            user_request,
            planner,
            execute_action,
            format_answer,
            tools,
            client
        )

        print("\nFinal Answer:")
        print(state["final_answer"])

    finally:
        # Always disconnect from MCP server
        await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())

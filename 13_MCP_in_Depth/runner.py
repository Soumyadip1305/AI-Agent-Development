from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

from mcp_client import *
from mcp_manager import *
from Planner import planner
from executor import execute_action
from loop import run_agent_loop

servers = [
    "time-mcp-server/server.py",
    "http://127.0.0.1:8000/mcp"
]


load_dotenv()

client = OpenAI( 
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):

    prompt = f"""
The user asked:

{state["user_request"]}

Actions performed:

{state["action"]}

Observations:

{state["observation"]}

You are the final answer generator for an AI Agent.

Rules:
1. Answer the original user request accurately.
2. Use observations only when they are relevant to the request.
3. Ignore irrelevant tool results.
4. Never use random values to answer mathematical questions.
5. For arithmetic, calculate the answer correctly.
6. Give a natural, concise answer.
11. For simple arithmetic, return FINISH immediately.
12. Never use roll_dice or random_number to answer arithmetic questions.
13. If a request can be answered using your own knowledge,
    do not call tools.
14. A tool result must only be used when it is relevant
    to the user's original request.
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


async def main():
    # Connect all MCP servers and create registry
    clients, tool_registry = await create_tool_registry(servers)

    try:
        print("\nAvailable Tools")
        print("----------------")

        for tool_name in tool_registry:
            print(tool_name)

        # Extract actual tool objects
        tools = [
            entry["tool"]
            for entry in tool_registry.values()
        ]

        user_request = input("\nUser : ")

        state = await run_agent_loop(
            user_request,
            planner,
            execute_action,
            format_answer,
            tools,
            tool_registry,
            clients
        )

        print("\nFinal Answer:", state["final_answer"])

    finally:
        await close_servers(clients)


if __name__ == "__main__":
    asyncio.run(main())
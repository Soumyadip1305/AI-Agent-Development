import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def is_memory_question(user_request):

    query = user_request.lower().strip()

    memory_questions = [
        "who am i",
        "what is my name",
        "what do you know about me",
        "what do you remember about me",
        "what are my interests",
        "what do i like"
    ]

    return any(question in query for question in memory_questions)

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools):

    descriptions = []

    for tool in tools:

        descriptions.append(
            f"Tool: {tool.name}\n"
            f"Description: {tool.description}"
        )

    return "\n\n".join(descriptions)


def planner(state, tools):

    pending_tasks = [
        item["task"]
        for item in state["tasks"]
        if item["status"] == "pending"
    ]

    if not pending_tasks:
        return "FINISH"

    available_tools = build_tool_descriptions(tools)

    prompt = f"""
You are an autonomous AI agent planner.

USER REQUEST:
{state["user_request"]}

PENDING TASKS:
{pending_tasks}

COMPLETED ACTIONS:
{state["actions"]}

OBSERVATIONS:
{state["observations"]}

PREVIOUS RESULTS:
{state["results"]}

RELEVANT MEMORIES:
{state["memories"]}

AVAILABLE MCP TOOLS:
{available_tools}

STRICT RULES:

1. Select exactly ONE pending task.

2. Copy the task exactly from the pending task list.

3. Select ONLY a tool from AVAILABLE MCP TOOLS.

4. Never invent a tool.

5. Never select a completed task.

6. Never repeat a successfully completed task.

7. If no pending tasks remain, return:
FINISH

8. If a pending task cannot be performed
   using available tools, return:
FINISH

9. Return exactly this format:

TASK: <exact task>
TOOL: <exact available tool name>

10. Do not provide explanations.

YOUR NEXT DECISION:
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are a strict AI agent planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return (
        response.choices[0].message.content or ""
    ).strip()
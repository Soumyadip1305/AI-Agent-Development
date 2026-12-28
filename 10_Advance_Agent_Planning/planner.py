import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools):
    descriptions = ""

    for tool in tools:
        descriptions += f"""
Tool:
{tool.name}

Description: 
{tool.description}

----------------------------
"""

    return descriptions


def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)

    pending_tasks = [
        item["task"]
        for item in state["tasks"]
        if item["status"] == "pending"
    ]

    prompt = f"""
You are an AI planner.

Your job is to select the next unfinished task
and the best tool to complete it.

User Request:
{state["user_request"]}

Pending Tasks:
{pending_tasks}

Completed Actions:
{state["action"]}

Observations:
{state["observation"]}

Intermediate Results:
{state["results"]}

Available Tools:
{tool_descriptions}

Rules:

1. Select only ONE pending task.
2. Copy the TASK exactly from the pending task list.
3. Do not select a completed task.
4. Select the best available tool.
5. Consider previous observations and results.
6. If an action failed, reconsider the task.
7. If there are no pending tasks, return ONLY:
FINISH

8. If tasks are pending, return exactly two lines:

TASK: <exact pending task>
TOOL: <tool_name>

9. Do not explain anything.

Next Decision:
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are an AI planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()

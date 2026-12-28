
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def decompose_task(user_request):

    prompt = f"""
You are an AI task planner.

Break the user's request into smaller tasks.

Rules:
1. Create only the tasks necessary to complete the request.
2. Put tasks in the correct execution order.
3. Each task should be a short action.
4. Return one task per line.
5. Do not number the tasks.
6. Do not explain anything.

User Request:
{user_request}
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant."
            },
            {
                "role": "user",
                "content": prompt
            },
        ],
    )

    result = response.choices[0].message.content.strip()

    tasks = []

    for task in result.splitlines():
        task = task.strip()

        if task:
            tasks.append(task)

    return tasks


def parse_action(action):

    task = None
    tool = None

    for line in action.splitlines():

        if line.startswith("TASK:"):
            task = line[5:].strip()

        elif line.startswith("TOOL:"):
            tool = line[5:].strip()

    return task, tool

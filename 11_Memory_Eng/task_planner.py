import os
import re
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def is_personal_statement(user_request):

    text = user_request.lower().strip()

    patterns = [
        r"^i am\b",
        r"^i'm\b",
        r"^my name is\b",
        r"^i love\b",
        r"^i like\b",
        r"^i enjoy\b",
        r"^i prefer\b",
        r"^i work\b",
        r"^i live\b",
        r"^i study\b"
    ]

    # Check whether this is a personal statement
    is_statement = any(
        re.search(pattern, text)
        for pattern in patterns
    )

    # If the user also explicitly requests an action,
    # do not classify it as a simple statement.
    action_words = [
        "generate",
        "create",
        "calculate",
        "roll",
        "tell me",
        "show me",
        "find",
        "get",
        "check"
    ]

    has_action = any(
        word in text
        for word in action_words
    )

    return is_statement and not has_action
def is_memory_question(user_request):

    text = user_request.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)

    memory_questions = [
        "who am i",
        "what is my name",
        "what do you know about me",
        "what do you remember about me",
        "what are my interests",
        "what do i like",
        "tell me about myself",
        "describe me"
    ]

    return text in memory_questions
def decompose_task(user_request, tools):

    if is_personal_statement(user_request):
        return []

    if is_memory_question(user_request):
        return []
    available_tools = "\n".join(
        f"- {tool.name}: {tool.description}"
        for tool in tools
    )

    prompt = f"""
You are an AI task decomposition system.

Break the user's request into smaller executable tasks.

AVAILABLE TOOLS:
{available_tools}

RULES:

1. Create tasks ONLY when an available tool
   can actually perform the required action.

2. Never invent tools or capabilities.

3. Do not create tasks for:
   - Greetings
   - Personal introductions
   - Personal statements
   - Casual conversation
   - General knowledge questions

4. Do not create unnecessary tasks.

5. Return one task per line.

6. Do not number or bullet tasks.

7. If no tool is required, return exactly:
NONE

USER REQUEST:
{user_request}
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are a precise task planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    result = (
        response.choices[0].message.content or ""
    ).strip()

    if result.upper() == "NONE":
        return []

    tasks = []

    for line in result.splitlines():

        task = line.strip()

        task = task.lstrip("-*•0123456789. ").strip()

        if not task or task.upper() == "NONE":
            continue

        tasks.append(task)

    return tasks
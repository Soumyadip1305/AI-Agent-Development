import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):

    prompt = f"""
You are an AI assistant with access to persistent user memory.

USER QUESTION:
{state["user_request"]}

RETRIEVED USER MEMORIES:
{state["memories"]}

TOOL RESULTS:
{state["observations"]}

TASKS:
{state["tasks"]}

INSTRUCTIONS:

1. Answer the user's actual question.
2. Use retrieved memories when answering questions about the user.
3. If the user asks who they are, use their remembered name
   and relevant personal facts.
4. Never invent personal information.
5. Never claim to have human hobbies, emotions,
   personal experiences, or preferences.
6. Never say "I also love cricket" or similar statements.
7. If relevant memories are unavailable, clearly say so.
8. Do not mention internal tools, planning, MCP,
   or agent implementation details.

Give a natural, concise and accurate answer.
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


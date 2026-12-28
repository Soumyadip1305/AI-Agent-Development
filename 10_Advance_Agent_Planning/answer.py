
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):

    prompt = f"""
The user asked:
{state['user_request']}

Completed Tasks:
{state['tasks']}

Observations:
{state['observation']}

Intermediate Results:
{state['results']}

Give the user a natural language and concise answer
based on the available information.

If some tasks failed or their results are missing,
do not invent results.

Do not include explanations or additional information.

Do not mention:
- planner
- agent loop
- MCP
- tools
- internal state
- internal reasoning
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

    return response.choices[0].message.content.strip()

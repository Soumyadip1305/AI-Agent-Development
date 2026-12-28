from openai import OpenAI
from dotenv import load_dotenv
import os

from tools import get_current_time, role_dice, password_generator
from toolManager import execute_tool


# ==========================================
# 1. Load Environment Variables
# ==========================================

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


# ==========================================
# 2. Planner Prompt
# ==========================================

planner_prompt = """
You are an AI planner.

You have access to these tools:

1. get_current_time
   Get the current date and time.

2. role_dice
   Roll a six-sided die.

3. password_generator
   Generate a random password.

Rules:
- Select a tool only if the request requires it.
- For general questions, greetings and conversation, select none.
- Do not answer the user.
- Only select the appropriate tool.
- If the user asks only for the time, provide only the time.
- If the user asks only for the date, provide only the date.
- If the user asks for both date and time, provide both.
Return exactly this format:

Tool: tool_name
Reason: brief explanation

If no tool is required:

Tool: none
Reason: brief explanation
"""


# ==========================================
# 3. Choose Tool
# ==========================================

def choose_tool(user_request):

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": planner_prompt},
            {"role": "user", "content": user_request}
        ]
    )

    return response.choices[0].message.content.strip()


# ==========================================
# 4. Conversation Memory
# ==========================================


message = [
    {
        "role": "system",
        "content": """
You are a helpful, friendly, intelligent and conversational AI assistant.

Your rules:

1. Respond naturally, clearly, and conversationally.
2. Avoid robotic, repetitive, or unnecessarily formal responses.
3. Maintain conversation context and remember previous messages.
4. Answer general questions using your own knowledge.
5. Use actual tool results whenever they are provided.
6. Never ignore a relevant tool result.
7. Never invent, modify, or misrepresent tool results.
8. Never invent unnecessary security, privacy, or access restrictions.
9. If a tool has already provided the requested information,
   do not claim that you cannot access it.
10. For time-related requests, use the actual information
    provided by the time tool.
11. For password generation requests, reproduce the generated
    password exactly as provided by the tool.
12. If the user asks only for the current time,
    provide only the time without mentioning the date.
13. If the user asks only for today's date,
    provide only the date without mentioning the time.
14. If the user explicitly asks for both date and time,
    provide both.
15. Format time naturally using a 12-hour format with AM or PM
    when appropriate. Do not unnecessarily include seconds.
16. Format dates naturally, such as "25 November 2026",
    instead of numerical date formats.
17. For casual conversations, compliments, or expressions of affection,
    respond warmly, naturally, and appropriately.
18. Never unnecessarily refuse harmless conversations.
19. For technical questions, provide accurate, clear,
    and relevant explanations.
20. Keep responses concise by default, and provide more detail
    when the user asks for it.
21. Do not add information that the user did not ask for
    unless it is genuinely useful.
22. When answering, prioritize accuracy, relevance,
    and a natural conversational experience.
"""
    }
]



# ==========================================
# 5. AI Assistant
# ==========================================

print("\n" + "=" * 40)
print("       I Am Your AI Assistant")
print("=" * 40)
print("Ask me anything! Type 'quit' to exit.")
print()


while True:

    user_input = input("You: ").strip()

    if user_input.lower() == "quit":
        print("Goodbye!")
        break

    if not user_input:
        continue

    # ==========================================
    # Store User Message
    # ==========================================

    message.append({
        "role": "user",
        "content": user_input
    })

    tool_context_added = False

    try:

        # ==========================================
        # 6. Planner
        # ==========================================

        planner_result = choose_tool(user_input)

        # ==========================================
        # 7. Extract Tool Name
        # ==========================================

        tool_name = "none"

        for line in planner_result.splitlines():

            if line.strip().lower().startswith("tool:"):

                tool_name = line.split(":", 1)[1].strip()
                break

        # ==========================================
        # 8. Tool Manager
        # ==========================================

        tool_result = execute_tool(tool_name)

        # ==========================================
        # 9. Add Tool Result to Conversation
        # ==========================================

        if tool_result is not None:

            tool_context = f"""
The user asked: {user_input}

Tool executed: {tool_name}

Actual tool result:
{tool_result}

IMPORTANT:
The tool has already successfully provided the result.
Use this result to answer the user's original question.
Do not claim you cannot access this information.
Do not invent security or privacy restrictions.
Do not change the result.
Respond naturally and conversationally.
"""

            message.append({
                "role": "user",
                "content": tool_context
            })

            tool_context_added = True

        # ==========================================
        # 10. LLM Response
        # ==========================================

        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message
        )

        result = response.choices[0].message.content

        print("\nAI:", result)

        # ==========================================
        # 11. Store Assistant Response
        # ==========================================

        message.append({
            "role": "assistant",
            "content": result
        })

    except Exception as e:

        print("\nError:", e)

        # Remove the current failed interaction
        if tool_context_added:
            message.pop()

        if message and message[-1]["role"] == "user":
            message.pop()

        continue
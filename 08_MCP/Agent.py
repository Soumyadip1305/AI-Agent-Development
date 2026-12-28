import asyncio

from openai import OpenAI
from dotenv import load_dotenv
import os

from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)


# ==========================================
# 1. Load Environment Variables
# ==========================================

load_dotenv()

# ==========================================
# 2. Ollama Client
# ==========================================

llm_client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


# ==========================================
# 2. Planner Prompt
# ==========================================

planner_prompt = """
You are an AI planner.

You have access to these tools:

1. roll_dice
   Roll a six-sided dice.

2. current_time
   Return current date and time.

3. current_date
   Return current date.

4. random_number
   Generate a random number between 1 and 100.

Rules:
- Select a tool only if the request requires it.
- For general questions, greetings and conversation, select none.
- Do not answer the user.
- Only select the appropriate tool.
- If the user asks for current time, select current_time.
- If the user asks for today's date, select current_date.
- If the user asks for both date and time, select current_time.
- Return exactly this format:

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

    response = llm_client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": planner_prompt},
            {"role": "user", "content": user_request}
        ]
    )

    return response.choices[0].message.content.strip()


"""  Now our Agent will perform 6 steps.
1. Connect to the mcp server
2. Discover all available tools 
3. Give the tool description to Ollama
4. Let Ollama choose the best tool
5. Execute the selected tool 
6. Generate a nature language rersponce 
"""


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


async def main():

    # Connect to MCP Server
    mcp_client = await connect()


    # ==========================================
    # AI Assistant Loop
    # ==========================================

        # ==========================================
    # AI Assistant Loop
    # ==========================================

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        # Add user message to conversation history
        message.append({
            "role": "user",
            "content": user_input
        })

        # ==========================================
        # 1. Agent chooses a tool
        # ==========================================

        planner_result = choose_tool(user_input)

        # Extract tool name
        tool_name = "none"

        for line in planner_result.splitlines():
            if line.strip().lower().startswith("tool:"):
                tool_name = line.split(":", 1)[1].strip()
                break

        # ==========================================
        # 2. Execute MCP Tool (if required)
        # ==========================================

        if tool_name != "none":

            tool_result = await execute_tool(
                mcp_client,
                tool_name
            )

            # Extract actual tool result
            actual_result = tool_result.content[0].text

            print(f"\n[Tool Used: {tool_name}]")

            # Add tool result to conversation
            message.append({
                "role": "user",
                "content": f"""
The tool `{tool_name}` was executed.

Actual tool result:
{actual_result}

Use this actual result to answer the user's question.
Do not invent or change the result.
"""
            })

        # ==========================================
        # 3. Generate Final AI Response
        # ==========================================

        response = llm_client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message
        )

        ai_response = response.choices[0].message.content

        # Add AI response to memory
        message.append({
            "role": "assistant",
            "content": ai_response
        })

        # Display final answer
        print(f"AI: {ai_response}\n")

    # Disconnect from MCP Server
    await disconnect(mcp_client)

asyncio.run(main())
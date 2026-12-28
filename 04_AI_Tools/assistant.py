
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import os
from toolManager import execute_tool

# ==========================================
# 1. Load Environment Variables
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


# ==========================================
# 2. Connect to Ollama
# ==========================================

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

# ==========================================
# 3. Initialize Conversation Memory
# ==========================================

message = [
    {
        "role": "system",
        "content": (
            "You are a helpful personal assistant. "
            "You can answer questions and remember "
            "the previous conversation. "
            "Use previous messages when answering "
            "questions about conversation history."
        )
    }
]

# ==========================================
# 4. AI Assistant
# ==========================================

print("\n" + "=" * 40)
print("       I Am Your AI Assistant")
print("=" * 40)
print("Ask me anything! Type 'quit' to exit.")
print()

while True:

    user_input = input("You: ")

    if user_input.lower() == "quit":
        print("Goodbye!")
        break

    # Store user message
    message.append({
        "role": "user",
        "content": user_input
    })

    tool_result = execute_tool(user_input)

    if tool_result is not None:
        print("Tool Result:", tool_result)
        result = tool_result

    else:

        try:
            response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=message
            )

            result = response.choices[0].message.content
            print("AI Response:", result)

        except Exception as e:
            print("Error:", e)
            message.pop()
            continue

    # Store assistant response or tool result
    message.append({
        "role": "assistant",
        "content": result
    })

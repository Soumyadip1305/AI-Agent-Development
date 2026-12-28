from openai import OpenAI
from dotenv import load_dotenv
import os

# Load configuration from the .env file
load_dotenv()

#create a client that communicates with Ollama
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

print("=" * 40)
print("       I Am Your AI Assistant")
print("=" * 40)
print("Ask me anything! Type 'quit' to exit.")
print()

memory = []
while True:
    user_input = input("You: ").strip()
    
    if user_input.lower() == "quit":
        print("\nAI: Goodbye! Have a great day.")
        break

    if not user_input:
        continue

    # Store user message
    memory.append({
        "role": "user",
        "content": user_input
    })
    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=memory
        )
        ai_response = response.choices[0].message.content

        memory.append({
            "role": "assistant",
            "content": ai_response
        })

        print("\nAI:", ai_response)
        print()

        for message in memory:
                    role = message["role"]
                    content = message["content"]
                    print(message)

    except Exception as e:
        print("\nError:", e)
        print()


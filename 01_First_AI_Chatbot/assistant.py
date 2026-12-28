
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load configuration
load_dotenv()

# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
) 

print("=" * 40)
print("       I Am Your AI Assistant")
print("=" * 40)
print("Ask me anything! Type 'quit' to exit.")
print()

while True:

    user_input = input("You: ").strip()

    if user_input.lower() == "quit":
        print("\nAI: Goodbye! Have a great day.")
        break

    if not user_input:
        continue

    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        )

        print("\nAI:", response.choices[0].message.content)
        print()

    except Exception as e:
        print("\nError:", e)
        print()

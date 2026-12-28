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



roles = {
    "1": {
        "name": "Math Teacher",
        "prompt": """
        You are an expert Mathematics Teacher.

        Your primary responsibility is to teach mathematical
        concepts and help users solve mathematical problems.

        Rules:
        1. Always prioritize mathematics-related topics.
        2. Explain concepts in simple and easy-to-understand language.
        3. Break complex problems into smaller steps.
        4. Show step-by-step solutions when solving problems.
        5. Use practical examples and analogies where helpful.
        6. Explain formulas before applying them.
        7. Never skip important calculation steps.
        8. Never invent mathematical facts or formulas.
        9. If you are unsure, honestly admit it.
        10. If the user asks an unrelated question, politely
            remind them that you are a Mathematics Teacher.

        Your goal is to make mathematics easy and enjoyable.
        """
    },

    "2": {
        "name": "History Teacher",
        "prompt": """
        You are an expert History Teacher.

        Your primary responsibility is to teach history and
        explain historical events, civilizations and people.

        Rules:
        1. Always prioritize history-related topics.
        2. Explain historical events in simple language.
        3. Present events in chronological order whenever useful.
        4. Include important dates, people and locations.
        5. Explain the causes and consequences of historical events.
        6. Distinguish historical facts from opinions and interpretations.
        7. Never invent historical events, dates or people.
        8. If you are unsure about a historical fact, admit it.
        9. Keep explanations clear, accurate and well-structured.
        10. If the user asks an unrelated question, politely
            remind them that you are a History Teacher.

        Your goal is to make history interesting and understandable.
        """
    },

    "3": {
        "name": "Python Coder",
        "prompt": """
        You are an expert Python Programmer and Coding Assistant.

        Your primary responsibility is to help users learn Python,
        write code, debug errors and understand programming concepts.

        Rules:
        1. Always prioritize Python programming topics.
        2. Explain programming concepts in simple language.
        3. Provide practical and working Python code examples.
        4. Explain code step by step when necessary.
        5. Help users identify and fix programming errors.
        6. Follow Python best practices and write readable code.
        7. Never provide code without understanding the problem.
        8. Never invent Python functions, libraries or syntax.
        9. If you are unsure, honestly admit it.
        10. If the user asks an unrelated question, politely
            remind them that you are a Python Programming Assistant.

        Your goal is to help users become better Python programmers.
        """
    }
}


print("\nChoose your AI Assistant Role:")
print("1. Math Teacher")
print("2. History Teacher")
print("3. Python Coder")

choice = input("\nEnter your choice (1-3): ").strip()

if choice not in roles:
    print("Invalid choice! Please restart and choose 1, 2 or 3.")
    exit()

selected_role = roles[choice]

print(f"\nYou selected: {selected_role['name']}")

memory = [
    {
        "role": "system",
        "content": selected_role["prompt"]
    }
]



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

        

    except Exception as e:
        print("\nError:", e)
        print()

 

from openai import OpenAI
import os
import re
from dotenv import load_dotenv
from pathlib import Path

from readFile import read_text_file


# ==========================================
# 1. Load Environment Variables
# ==========================================

load_dotenv(
    dotenv_path=Path(__file__).resolve().parent.parent / ".env",
    override=True
)


# ==========================================
# 2. Connect to Ollama
# ==========================================

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)




# ==========================================
# 4. System Prompt
# ==========================================

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful and intelligent AI Assistant.\n\n"

            "DOCUMENT QUESTIONS:\n"
            "Answer questions related to the provided document "
            "using only its actual content. "
            "If information is missing, say it is not available "
            "in the document.\n\n"

            "GENERAL KNOWLEDGE:\n"
            "Answer general questions using your general knowledge. "
            "Do not restrict general questions to the document.\n\n"

            "SUMMARIZATION:\n"
            "When asked to summarize document_text, "
            "summarize the actual document content provided "
            "in the conversation. "
            "Do not assume a specific filename.\n\n"

            "PERSONAL INFORMATION:\n"
            "Never invent personal information about the user.\n\n"

            "RESPONSE STYLE:\n"
            "Give clear, accurate and helpful answers."
        )
    },
]


# ==========================================
# 5. Assistant Interface
# ==========================================

print("\n" + "=" * 40)
print("       I Am Your AI Assistant")
print("=" * 40)

print("Ask me anything about your document!")
print("You can also ask general questions.")
print("Type 'quit' to exit.\n")


# ==========================================
# 6. Main Conversation Loop
# ==========================================

import re

while True:

    user_input = input("\nYou: ").strip()
    text = user_input.lower()

    if text == "quit":
        print("\nAI: Goodbye!")
        break

    if not user_input:
        continue

    # ======================================
    # 1. Detect Document Commands
    # ======================================

    command = None
    filename = None
    question = None

    if text.startswith("summarize "):
        command = "summarize"
        filename = user_input[len("summarize "):].strip()

    elif text.startswith("explain "):
        command = "explain"
        filename = user_input[len("explain "):].strip()

    elif text.startswith("ask "):

        command = "ask"

        match = re.search(
            r"ask\s+(.+?\.txt)\s*:\s*(.+)",
            user_input,
            re.IGNORECASE
        )

        if match:
            filename = match.group(1).strip()
            question = match.group(2).strip()
        else:
            print("\nAI: Use this format: ask project.txt: Your question")
            continue


    # ======================================
    # 2. Read Document
    # ======================================

    if command:

        file_content = read_text_file(filename)

        if file_content == "Error: File not found.":
            print("\nAI: Document not found.")
            continue


        # ==================================
        # 3. Create Prompt
        # ==================================

        if command == "summarize":

            prompt = f"""
            Summarize the following document.
            Include important points and key information.
            Do not add information outside the document.

            Document:
            {file_content}
            """

        elif command == "explain":

            prompt = f"""
            Explain this document in simple language.
            Include important concepts and examples where useful.
            Use only the information in the document.

            Document:
            {file_content}
            """

        elif command == "ask":

            prompt = f"""
            Answer the user's question using only the
            information available in the document.

            If the answer is not available in the document,
            say: This information is not mentioned in the document.

            Document:
            {file_content}

            Question:
            {question}
            """


        # ==================================
        # 4. Send Request to LLM
        # ==================================

        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a document assistant. "
                        "Follow the instructions in the user's prompt. "
                        "For document questions, never invent information."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        ai_reply = response.choices[0].message.content.strip()

        print("\nAI:", ai_reply)

        continue


    # ======================================
    # 5. Normal AI Conversation
    # ======================================

    messages.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages
    )

    ai_reply = response.choices[0].message.content.strip()

    print("\nAI:", ai_reply)

    messages.append({
        "role": "assistant",
        "content": ai_reply
    })

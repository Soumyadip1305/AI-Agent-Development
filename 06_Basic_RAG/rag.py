
from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv
import numpy as np
import os


# ==========================================
# 1. Load Environment Variables
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)

MODEL = os.getenv("MODEL")

if not MODEL:
    raise ValueError("MODEL not found in .env file")


# ==========================================
# 2. Create AI Client
# ==========================================

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


# ==========================================
# 3. Load Knowledge Base Documents
# ==========================================

def load_documents():

    documents = {}

    folder = Path(__file__).resolve().parent / "knowledge"

    for file in folder.glob("*.txt"):
        documents[file.name] = file.read_text(encoding="utf-8")

    return documents


# ==========================================
# 4. Generate Embeddings
# ==========================================

def embeddings(content):

    response = client.embeddings.create(
        model="nomic-embed-text",
        input=content
    )

    return response.data[0].embedding


# ==========================================
# 5. Calculate Cosine Similarity
# ==========================================

def cosine_similarity(vec1, vec2):

    v1 = np.array(vec1)
    v2 = np.array(vec2)

    dot_product = np.dot(v1, v2)

    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)

    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0

    return dot_product / (norm_v1 * norm_v2)


# ==========================================
# 6. Create Document Embeddings
# ==========================================

def create_document_embeddings(documents):

    documents_embeddings = {}

    for file_name, content in documents.items():

        documents_embeddings[file_name] = embeddings(content)

    return documents_embeddings


# ==========================================
# 7. Retrieve Relevant Document
# ==========================================

def retrieve(user_question, documents, documents_embeddings):

    user_embedding = embeddings(user_question)

    best_document = None
    best_score = -1

    for file_name, doc_embedding in documents_embeddings.items():

        score = cosine_similarity(user_embedding, doc_embedding)

        print(f"{file_name}: {score:.4f}")

        if score > best_score:

            best_score = score
            best_document = file_name

    if best_document is None:
        return None, None, 0.0

    return best_document, documents[best_document], best_score


# ==========================================
# 8. Generate AI Response
# ==========================================

def generate_response(user_question, retrieved_context, messages):

    prompt = f"""
Answer the user's question using the provided context.

If the context does not contain the answer, clearly say that
you don't have enough information in the knowledge base.

Context:
{retrieved_context}

Question:
{user_question}
"""

    messages.append({
        "role": "user",
        "content": prompt
    })

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages
    )

    answer = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": answer
    })

    return answer


# ==========================================
# 9. Main Application
# ==========================================

def main():

    print("=" * 45)
    print("          MY RAG AI ASSISTANT")
    print("=" * 45)

    # Load documents
    documents = load_documents()

    if not documents:
        print("No documents found in knowledge folder.")
        return

    documents_embeddings = create_document_embeddings(documents)

    print("-" * 45)

    # Conversation memory
    messages = [
        {
            "role": "system",
            "content": """
You are a helpful AI assistant.

Rules:
1. Answer questions using the provided knowledge context.
2. Remember the previous conversation.
3. Understand follow-up questions using conversation history.
4. Do not invent information that is not available.
5. If the context does not contain the answer, say so.
"""
        }
    ]

    # Continuous conversation loop
    while True:

        user_question = input("\nYou: ").strip()

        if user_question.lower() in ["quit", "exit", "bye"]:
            print("\nAI: Goodbye! Have a nice day.")
            break

        if not user_question:
            continue

        try:

            # Retrieve relevant document
            print("\nSearching Knowledge Base...")

            file_name, context, score = retrieve(
                user_question,
                documents,
                documents_embeddings
            )

            if file_name is None:
                print("\nAI: No documents are available.")
                continue

            print(f"\nRetrieved Document: {file_name}")
            print(f"Similarity Score: {score:.4f}")

            # Generate response with memory
            answer = generate_response(
                user_question,
                context,
                messages
            )

            print("\nAI:", answer)

        except Exception as e:

            print("\nError:", e)


# ==========================================
# 10. Run Application
# ==========================================

if __name__ == "__main__":
    main()

from pathlib import Path

def load_documents():
    documents={}
    # Get the path to the "documents" folder
    folder = Path(__file__).resolve().parent / "knowledge"

 
    for file in folder.glob("*.txt"):
        documents[file.name] =file.read_text(encoding="utf-8")
    return documents

def retrieve(question):
    documents = load_documents()
    for name, text in documents.items():
        if question.lower() in text.lower():
            return f"Found in {name}: {text}..."
    return "No relevant document found."
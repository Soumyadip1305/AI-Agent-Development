from retriever import load_documents
from retriever import retrieve

"""

for name, text in documents.items():
    print(f"Document Name: {name}")
    print(f"Content: {text[:100]}...")
    print("-" * 40)
"""

question = "mysql"

result = retrieve(question)

print(result)

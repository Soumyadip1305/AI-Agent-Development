from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1", 
    api_key="ollama"
)

response = client.embeddings.create(
    model="nomic-embed-text",
    input="Hello, world!"
)

embedding=response.data[0].embedding
print("Embedding:", embedding)
print("Embedding Length:", len(embedding))
print("Embedding Type:", type(embedding))
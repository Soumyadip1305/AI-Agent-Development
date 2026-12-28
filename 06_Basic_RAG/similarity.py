import numpy as np
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


def cosine_similarity(vec1, vec2):

    v1 = np.array(vec1)
    v2 = np.array(vec2)

    dot_product = np.dot(v1, v2)

    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)

    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0

    return dot_product / (norm_v1 * norm_v2)


t1 = "Python is a programming language."

t2 = "Python is a snakeS."


response1 = client.embeddings.create(
    model="nomic-embed-text",
    input=t1
)

response2 = client.embeddings.create(
    model="nomic-embed-text",
    input=t2
)


embedding1 = response1.data[0].embedding
embedding2 = response2.data[0].embedding


print("Similarity:", cosine_similarity(embedding1, embedding2))
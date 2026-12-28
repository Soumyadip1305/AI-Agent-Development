
from chunker import *
from embeddings import *
from chroma_store import (
    search as chroma_search,
    add_chunks)
from retriver import *
from reRanker import *

def build_rag(text,source):
    chunks=create_chunks(text,source=source,chunk_size=200,overlap=50)

    embedded_chunks=embed_chunks(chunks)

    add_chunks(embedded_chunks)
    return embedded_chunks


def retriv(query, top_k=5):
    query_embedding = create_embedding(query)

    sementic_result = chroma_search(
        query_embedding,
        top_k=top_k
    )

    candidates = []

    documents = sementic_result["documents"][0]
    metadatas = sementic_result["metadatas"][0]
    distances = sementic_result["distances"][0]

    for i in range(len(documents)):
        text = documents[i]
        metadata = metadatas[i]
        distance = distances[i]

        # Convert distance into semantic similarity score
        semantic = 1 / (1 + distance)

        # Calculate keyword matching score
        keyword = keyword_score(query, text)

        # Combine semantic and keyword scores
        combined = 0.7 * semantic + 0.3 * keyword

        candidates.append({
            "text": text,
            "source": metadata["source"],
            "chunk_id": metadata["chunk_id"],
            "semantic_score": semantic,
            "keyword_score": keyword,
            "combined_score": combined
        })

    # Sort AFTER processing all candidates
    candidates.sort(
        key=lambda item: item["combined_score"],
        reverse=True
    )

    candidates = candidates[:top_k]

    # Send all top candidates to reranker
    return reranker(query, candidates, top_k=3)
    
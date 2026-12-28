import chromadb

# This loads the ChromaDB library so that our Python
# program can interact with a vector database.

client = chromadb.PersistentClient(path="./chroma_db")

# We are creating a ChromaDB client.
#
# PersistentClient means:
# Store the database on disk so that it remains available
# even after the Python program stops.
#
# "./chroma_db" is the folder where ChromaDB stores its data.


collection = client.get_or_create_collection(name="documents")

# A collection is like a logical container inside ChromaDB.
# We can think of it roughly like a table in a traditional database.
#
# For our application, we create a collection called:
# "documents"
#
# get_or_create_collection():
# If the collection already exists, use it.
# If it doesn't exist, create it.


def add_chunks(chunks):

    # Remember, our chunks already look something like:
    #
    # {
    #     "text": "Python was created by Guido van Rossum...",
    #     "source": "python.txt",
    #     "id": 0,
    #     "embedding": [0.12, -0.45, 0.78, ...]
    # }
    #
    # This function's job is:
    # Take these chunks and store them in ChromaDB.


    documents = []
    embeddings = []
    ids = []
    metadatas = []

    # Why four lists?
    #
    # Because each chunk has four important pieces of information:
    #
    # 1. documents:
    #    Original text of the chunk.
    #
    # 2. embeddings:
    #    Numerical vector representation of the text.
    #
    # 3. ids:
    #    A unique identifier for each chunk.
    #    Example: python.txt_0
    #
    # 4. metadatas:
    #    Additional information about the chunk.
    #    Example: source = python.txt, chunk_id = 0


    for chunk in chunks:

        # Extract the original text from each chunk.
        documents.append(chunk["text"])

        # Extract the embedding vector from each chunk.
        embeddings.append(chunk["embedding"])

        # # Why do we need an ID?
        # Because ChromaDB needs to distinguish one
        # stored record from another.
        # Think of it like an ID number in a database.

        ids.append(f'{chunk["source"]}_{chunk["chunk_id"]}')

        # Store additional information as metadata.
        metadatas.append({
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"]
        })


    # Now all four lists are ready.
    #
    # # upsert basically means: Insert these
    # records, or update them if the same IDs
    # already exist.
    #
    # ChromaDB stores the document, embedding, ID and metadata
    # together as one record.

    collection.upsert(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas
    )

def search(query_embedding,top_k=5):
    return collection.query(
        query_embeddings=[query_embedding],n_results=top_k
    )

# This asks ChromaDB: Find the chunks whose
# embeddings are most similar to this query
# embedding.
# And: top_k=5 means:
# Give me the top 5 results.
# Now ChromaDB maintains:
# ID
# ├── Document
# ├── Embedding
# └── Metadata
# And because we use PersistentClient, the
# database survives application restarts
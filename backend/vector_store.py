
import chromadb

from backend.document_processor import process_documents
from backend.embedding_service import generate_embedding

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_DB_PATH = BASE_DIR / "chroma_db"

# Create a persistent ChromaDB database
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)

# Create or access our collection
collection = client.get_or_create_collection(
    name="orvel_knowledge"
)


def store_documents():

    chunks = process_documents()

    # Delete the old collection
    client.delete_collection(name="orvel_knowledge")

    # Create a fresh collection
    collection = client.create_collection(
        name="orvel_knowledge"
    )

    # Generate embeddings and store updated chunks
    for chunk in chunks:

        embedding = generate_embedding(chunk["content"])

        collection.add(
            ids=[f'{chunk["filename"]}_{chunk["chunk_id"]}'],
            documents=[chunk["content"]],
            embeddings=[embedding],
            metadatas=[{
                "filename": chunk["filename"],
                "chunk_id": chunk["chunk_id"]
            }]
        )

    print("Documents stored successfully!")
    print("Total chunks stored:", collection.count())



if __name__ == "__main__":
    store_documents()

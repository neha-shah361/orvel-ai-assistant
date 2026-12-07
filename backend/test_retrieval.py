
import chromadb

from backend.embedding_service import generate_embedding
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_DB_PATH = BASE_DIR / "chroma_db"
# Connect to our existing database
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)

# Access the existing collection
collection = client.get_collection(
    name="orvel_knowledge"
)


def search_knowledge_base(question):

    # Convert customer's question into an embedding
    question_embedding = generate_embedding(question)

    # Search for the 3 most relevant chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )

    return results


if __name__ == "__main__":

    question = "What payment methods do you accept?"

    results = search_knowledge_base(question)

    print("\nCustomer question:", question)

    print("\nRetrieved information:")

for document, distance in zip(
        results["documents"][0],
        results["distances"][0]
):

    print("\n-------------------------")
    print("Distance:", distance)
    print("Content:", document)

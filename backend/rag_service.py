from pathlib import Path
import chromadb

from backend.embedding_service import generate_embedding
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Connect to ChromaDB
client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db")
)


# Connect to Gemini
gemini_client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def check_relevance(question, context):
    prompt = f"""
    You are evaluating document relevance for an
    AI customer support assistant.

    Customer question:
    {question}

    Retrieved documents:
    {context}

    Determine whether the retrieved documents contain
    information that can help answer the customer's question.

    Rules:
    1. If the documents contain relevant information,
       return RELEVANT.
    2. If the documents do not contain useful information,
       return IRRELEVANT.
    3. Return only one word: RELEVANT or IRRELEVANT.
    """

    response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip().upper()

    return result == "RELEVANT"


def generate_rag_response(question):

    collection = client.get_collection(
        name="orvel_knowledge"
    )

    # 1. Convert customer question into an embedding
    question_embedding = generate_embedding(question)

    # 2. Retrieve the 3 most relevant chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=2
    )

    # 3. Extract retrieved documents and their distances
    retrieved_documents = results["documents"][0]
    distances = results["distances"][0]
    retrieved_metadata = results["metadatas"][0]

    print("Retrieved sources:")

    for metadata in retrieved_metadata:
        print(metadata["filename"])
    print("Retrieved distances:", distances)

    # 4. Combine retrieved chunks into one context
    context = "\n\n".join(retrieved_documents)

    # 5. Check whether retrieved context is relevant
    is_relevant = check_relevance(question, context)

    if not is_relevant:
        return {
        "reply": (
            "Hello! I don't have that information.\n\n"
            "Please contact Orvel support:\n"
            "Email: orveljewellery@gmail.com\n"
            "WhatsApp: +91 9370525159"
            ),
        "sources": []
        }
    print("Retrieved context:")
    print(context)

    # 6. Extract unique source filenames
    sources = list(dict.fromkeys(
        metadata["filename"]
        for metadata in retrieved_metadata
    ))

    # 7. Prepare prompt for Gemini
    prompt = f"""
    You are the official customer support assistant
    for Orvel, an online jewellery brand.

    Answer the customer's question using ONLY the
    information provided in the context below.

    Rules:
    1. Do not invent policies or information.
    2. If the answer is not available in the context,
       say you don't have that information.
    3. Be polite, friendly and concise.
    4. Never make unsupported guarantees.
    If the answer is not available in the provided context:
    5. Do not guess or make up an answer.
    6. Politely explain that you don't have this information.
    7. Ask the customer to contact Orvel support:
    Email: orveljewellery@gmail.com
    WhatsApp: +91 9370525159

    Context:
    {context}

    Customer question:
    {question}

    Answer:
    """

    # 6. Generate response using Gemini
    response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "reply": response.text,
        "sources": sources
    }


if __name__ == "__main__":

    question = "How long does delivery take?"

    collection = client.get_collection(
        name="orvel_knowledge"
    )

    question_embedding = generate_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=2
    )

    retrieved_documents = results["documents"][0]
    retrieved_metadata = results["metadatas"][0]

    print("\nCustomer question:", question)

    print("\nRetrieved sources:")

    for metadata in retrieved_metadata:
        print(metadata["filename"])

    context = "\n\n".join(retrieved_documents)

    relevance = check_relevance(question, context)

    print("\nRelevance:", relevance)


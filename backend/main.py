from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from backend.rag_service import generate_rag_response
from backend.vector_store import store_documents
import urllib.request
import json

# Initialize FastAPI
app = FastAPI(title="Orvel AI Assistant")


def check_server_location():
    import urllib.request
    import json

    try:
        with urllib.request.urlopen(
                "https://ipwho.is/", timeout=15
        ) as response:
            data = json.loads(response.read())

        print("LOCATION CHECK SUCCESS:", data.get("success"))
        print("SERVER COUNTRY:", data.get("country"))
        print("SERVER REGION:", data.get("region"))
        print("SERVER CITY:", data.get("city"))

    except Exception as e:
        print("Location check failed:", str(e))


@app.on_event("startup")
def startup_event():
    check_server_location()
    store_documents()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model
class ChatRequest(BaseModel):
    message: str


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Orvel AI Assistant is running!"
    }


# Chat endpoint using RAG
@app.post("/chat")
def chat(request: ChatRequest):
    result = generate_rag_response(request.message)

    return result

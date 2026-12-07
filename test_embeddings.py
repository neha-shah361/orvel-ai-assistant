
from backend.embedding_service import generate_embedding

text = "Orvel usually processes refunds one day after approval."

vector = generate_embedding(text)

print("Embedding generated successfully!")
print("Number of dimensions:", len(vector))
print("First 10 values:", vector[:10])

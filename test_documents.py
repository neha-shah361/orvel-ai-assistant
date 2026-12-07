from backend.document_processor import process_documents

chunks = process_documents()

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n--------------------------------")
    print("File:", chunk["filename"])
    print("Chunk ID:", chunk["chunk_id"])
    print("Characters:", len(chunk["content"]))
    print("Content:", chunk["content"])

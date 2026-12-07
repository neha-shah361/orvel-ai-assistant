from pathlib import Path
import re

# Locate the knowledge_base folder
BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"


def load_documents():
    documents = []

    for file_path in KNOWLEDGE_BASE_DIR.glob("*.txt"):
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

            documents.append({
                "filename": file_path.name,
                "content": content
            })

    return documents


def get_overlap_text(text, overlap_size):

    # Split text into complete sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    overlap_sentences = []
    current_length = 0

    # Select complete sentences from the end
    for sentence in reversed(sentences):

        sentence = sentence.strip()

        if not sentence:
            continue

        if current_length + len(sentence) > overlap_size:
            # Keep at least the last complete sentence
            if not overlap_sentences:
                overlap_sentences.insert(0, sentence)
            break

        overlap_sentences.insert(0, sentence)
        current_length += len(sentence) + 1

    return " ".join(overlap_sentences)


def chunk_text(text, chunk_size=500, overlap=100):
    # Split document into paragraphs
    paragraphs = re.split(r"\n\s*\n", text.strip())

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # If paragraph is larger than chunk size,
        # split it into sentences
        if len(paragraph) > chunk_size:

            sentences = re.split(
                r'(?<=[.!?])\s+',
                paragraph
            )

        else:
            sentences = [paragraph]

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            # Add sentence if it fits
            if len(current_chunk) + len(sentence) <= chunk_size:

                if current_chunk:
                    current_chunk += " "

                current_chunk += sentence

            else:

                # Save existing chunk
                if current_chunk:
                    chunks.append(current_chunk)

                # Keep overlap from previous chunk
                overlap_text = get_overlap_text(
                    current_chunk,
                    overlap
                ) if current_chunk else ""

                current_chunk = (
                    overlap_text + " " + sentence
                    if overlap_text else sentence
                )

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def process_documents():
    documents = load_documents()

    all_chunks = []

    for document in documents:

        chunks = chunk_text(document["content"])

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "filename": document["filename"],
                "chunk_id": index,
                "content": chunk
            })

    return all_chunks

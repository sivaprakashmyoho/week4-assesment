
from pathlib import Path

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "data" / "company_hr_policy.pdf"
DB_PATH = BASE_DIR / "chroma_db"

CHUNK_SIZE = 512
CHUNK_OVERLAP = 50

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "hr_policy"


def load_pdf(pdf_path):
    reader = PdfReader(str(pdf_path))

    pages = []

    for page_number, page in enumerate(
        reader.pages[19:39], start=20
    ):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": page_number,
                "content": text
            })

    return reader, pages


def split_text(text, chunk_size, overlap):
    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def create_chunks(pages):
    chunks = []

    for page in pages:
        page_chunks = split_text(
            page["content"],
            CHUNK_SIZE,
            CHUNK_OVERLAP
        )

        for chunk in page_chunks:
            chunks.append({
                "page": page["page"],
                "content": chunk
            })

    return chunks


def main():
    print("========== PDF LOADING ==========")

    reader, pages = load_pdf(PDF_PATH)

    print("Total PDF pages:", len(reader.pages))
    print("Selected pages:", len(pages))

    # Create chunks
    chunks = create_chunks(pages)

    print("\n========== CHUNKING ==========")
    print("Total chunks:", len(chunks))

    # Load embedding model
    print("\n========== EMBEDDING MODEL ==========")

    model = SentenceTransformer(MODEL_NAME)

    print("Embedding model loaded:", MODEL_NAME)

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(texts)

    print("Embedding shape:", embeddings.shape)

    # Create persistent ChromaDB
    print("\n========== CHROMADB STORAGE ==========")

    client = chromadb.PersistentClient(path=str(DB_PATH))

    # Recreate collection to avoid duplicate IDs on reruns
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME
    )

    collection.add(
        ids=[f"chunk_{i}" for i in range(len(chunks))],
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=[
            {"page": chunk["page"]}
            for chunk in chunks
        ]
    )

    print("ChromaDB collection created successfully!")
    print("Stored documents:", collection.count())
    print("Database location:", DB_PATH)

    # Semantic search test
    print("\n========== SEMANTIC SEARCH ==========")

    query = "What is the policy for employee absence from work?"

    query_embedding = model.encode([query])

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=3
    )

    for i, document in enumerate(
        results["documents"][0], start=1
    ):
        metadata = results["metadatas"][0][i - 1]

        print(f"\nResult {i}")
        print("Page:", metadata["page"])
        print("Content:", document[:400])


if __name__ == "__main__":
    main()

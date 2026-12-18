
from pathlib import Path
from pypdf import PdfReader


PDF_PATH = Path("data/company_hr_policy.pdf")
CHUNK_OVERLAP = 50


def split_text(text, chunk_size, chunk_overlap):
    """Split text into chunks with consistent character overlap."""

    if chunk_overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    text = text.strip()
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Prefer ending at a natural word boundary.
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - chunk_overlap

    return chunks


def create_chunks(pages, chunk_size):
    result = []

    for page in pages:
        page_chunks = split_text(
            page["content"],
            chunk_size,
            CHUNK_OVERLAP
        )

        for chunk in page_chunks:
            result.append({
                "page": page["page"],
                "content": chunk
            })

    return result


# Load PDF
reader = PdfReader(str(PDF_PATH))

# Select PDF pages 20–39
pages = []

for page_number, page in enumerate(reader.pages[19:39], start=20):
    text = page.extract_text() or ""

    if text.strip():
        pages.append({
            "page": page_number,
            "content": text
        })


# Create chunks using three configurations
chunks_512 = create_chunks(pages, 512)
chunks_256 = create_chunks(pages, 256)
chunks_1024 = create_chunks(pages, 1024)


# Display results
print("========== PDF INFORMATION ==========")
print("Total PDF pages:", len(reader.pages))
print("Pages selected:", len(pages))

print("\n========== CHUNK COMPARISON ==========")
print("Chunks (512/50):", len(chunks_512))
print("Chunks (256/50):", len(chunks_256))
print("Chunks (1024/50):", len(chunks_1024))

print("\n========== THREE SAMPLE CHUNKS ==========")

for index, chunk in enumerate(chunks_512[:3], start=1):
    print(f"\n--- Sample Chunk {index} ---")
    print("Page number:", chunk["page"])
    print("Content:")
    print(chunk["content"])


print("\n========== OVERLAP EXPLANATION ==========")
print("1. Overlap repeats the ending text of one chunk in the next chunk.")
print("2. It helps preserve context when information crosses chunk boundaries.")
print("3. A 50-character overlap reduces the chance of losing important context.")

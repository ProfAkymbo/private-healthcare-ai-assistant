
import json
import re
from pathlib import Path

import faiss
import numpy as np
from fastembed import TextEmbedding


ROOT = Path(__file__).resolve().parent.parent
DOCUMENT_DIR = ROOT / "ingestion" / "documents"
DATA_DIR = ROOT / "data"

INDEX_FILE = DATA_DIR / "medical.index"
METADATA_FILE = DATA_DIR / "metadata.json"

MODEL_NAME = "BAAI/bge-small-en-v1.5"


def chunk_text(text, max_words=180):
    """Split text into manageable word-based chunks."""

    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    chunks = []

    for paragraph in paragraphs:
        words = paragraph.split()

        for start in range(0, len(words), max_words):
            chunk = " ".join(
                words[start:start + max_words]
            )

            if chunk:
                chunks.append(chunk)

    return chunks


def ingest_documents():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    embedding_model = TextEmbedding(
        model_name=MODEL_NAME
    )

    documents = []

    for file_path in DOCUMENT_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8")

        chunks = chunk_text(text)

        for position, chunk in enumerate(chunks):
            documents.append({
                "text": chunk,
                "source": file_path.name,
                "chunk": position
            })

    if not documents:
        raise RuntimeError("No documents found.")

    passages = [
        "passage: " + item["text"]
        for item in documents
    ]

    vectors = np.asarray(
        list(embedding_model.embed(passages)),
        dtype="float32"
    )

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    faiss.write_index(
        index,
        str(INDEX_FILE)
    )

    METADATA_FILE.write_text(
        json.dumps(documents, indent=2),
        encoding="utf-8"
    )

    print(f"Documents indexed: {len(documents)}")
    print(f"Vector dimensions: {vectors.shape[1]}")
    print(f"Index saved: {INDEX_FILE}")


if __name__ == "__main__":
    ingest_documents()

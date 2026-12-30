
import json
from pathlib import Path

import faiss
import numpy as np
from fastembed import TextEmbedding


ROOT = Path(__file__).resolve().parent.parent

INDEX_FILE = ROOT / "data" / "medical.index"
METADATA_FILE = ROOT / "data" / "metadata.json"

MODEL_NAME = "BAAI/bge-small-en-v1.5"

_embedding_model = None
_index = None
_metadata = None


def load_resources():
    global _embedding_model, _index, _metadata

    if not INDEX_FILE.exists():
        raise RuntimeError("FAISS index not found. Run ingestion first.")

    if _embedding_model is None:
        _embedding_model = TextEmbedding(
            model_name=MODEL_NAME
        )

    if _index is None:
        _index = faiss.read_index(str(INDEX_FILE))

    if _metadata is None:
        _metadata = json.loads(
            METADATA_FILE.read_text(encoding="utf-8")
        )


def retrieve_documents(question, top_k=3):
    load_resources()

    query_vector = np.asarray(
        list(
            _embedding_model.query_embed(
                "query: " + question
            )
        ),
        dtype="float32"
    )

    faiss.normalize_L2(query_vector)

    scores, indices = _index.search(
        query_vector,
        min(top_k, len(_metadata))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue

        item = _metadata[idx]

        results.append({
            "text": item["text"],
            "source": item["source"],
            "score": float(score)
        })

    return results


def build_context(results):
    return "\n\n".join(
        f"Source: {item['source']}\n{item['text']}"
        for item in results
    )

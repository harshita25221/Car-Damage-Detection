"""
rag/ingest.py

Run ONCE (and again whenever you add or replace a policy PDF):

    python -m rag.ingest              # index everything in data/manifest.csv
    python -m rag.ingest --dry-run    # only chunk and print statistics (no models needed)
    python -m rag.ingest --dry-run --show-tables   # also print every table chunk, to check them by eye
    python -m rag.ingest --rebuild    # wipe the vector store and start again

Pipeline: manifest.csv -> PDF -> chunks (rag/chunking.py) -> embeddings -> Chroma.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from rag.chunking import chunk_pdf

MANIFEST = Path("data/manifest.csv")
VECTORSTORE_DIR = Path("vectorstore")
COLLECTION = "policy_library"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"   # small, runs on CPU
BATCH = 64

_embedder = None


def get_embedder():
    """Loads the embedding model once. Shared with rag/retrieve.py so the
    SAME model is used for documents and questions."""
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer(EMBED_MODEL)
    return _embedder


def embed(texts: list[str]) -> list[list[float]]:
    vecs = get_embedder().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vecs]


def get_collection(rebuild: bool = False):
    import chromadb
    client = chromadb.PersistentClient(path=str(VECTORSTORE_DIR))
    if rebuild:
        try:
            client.delete_collection(COLLECTION)
        except Exception:
            pass
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def read_manifest() -> list[dict]:
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return [row for row in csv.DictReader(f)]


def clean_metadata(meta: dict) -> dict:
    """Chroma accepts only str / int / float / bool, never None."""
    return {k: ("" if v is None else v) for k, v in meta.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--show-tables", action="store_true",
                    help="print every table chunk so you can compare it with the PDF")
    args = ap.parse_args()

    rows = read_manifest()
    if not rows:
        sys.exit(f"{MANIFEST} has no rows.")

    all_chunks = []
    for row in rows:
        pdf = Path(row["file"])
        if not pdf.is_file():
            print(f"[skip] not found: {pdf}")
            continue
        chunks = chunk_pdf(pdf, row)
        kinds = Counter(c.metadata["kind"] for c in chunks)
        print(f"[chunked] {row['file']}: {len(chunks)} chunks {dict(kinds)}")
        if args.show_tables:
            for c in chunks:
                if c.metadata["kind"] == "table":
                    print(f"\n--- {c.id} (page {c.metadata['page_start']}) ---\n{c.text}\n")
        all_chunks.append((row["file"], chunks))

    total = sum(len(c) for _, c in all_chunks)
    print(f"\nTotal chunks: {total}")
    if args.dry_run:
        return

    col = get_collection(rebuild=args.rebuild)
    for file, chunks in all_chunks:
        # replace this file's old chunks, so re-running never creates duplicates
        col.delete(where={"file": file})
        for i in range(0, len(chunks), BATCH):
            part = chunks[i:i + BATCH]
            col.add(
                ids=[c.id for c in part],
                documents=[c.text for c in part],
                embeddings=embed([c.text for c in part]),
                metadatas=[clean_metadata(c.metadata) for c in part],
            )
        print(f"[indexed] {file}")
    print(f"\nDone. Collection '{COLLECTION}' now holds {col.count()} chunks.")


if __name__ == "__main__":
    main()
import os
from pathlib import Path

import PyPDF2
import docx

from src.chunking.chunker import Chunker
from src.database.connection import db_cursor
from src.embeddings.embedder import Embedder


def extract_text(file_path: str) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            return "\n".join(page.extract_text() or "" for page in reader.pages)

    if suffix == ".docx":
        doc = docx.Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs)

    if suffix == ".txt":
        return path.read_text(encoding="utf-8")

    raise ValueError(f"Unsupported file type: {suffix}")


def ingest(file_path: str, source: str | None = None) -> tuple[int, int]:
    """
    Extract text from a file, chunk it, embed each chunk, and store in the DB.
    Returns (document_id, chunks_created).
    """
    filename = os.path.basename(file_path)
    text = extract_text(file_path)

    chunker = Chunker()
    embedder = Embedder()

    chunks = chunker.chunk(text)
    texts = [c.content for c in chunks]
    embeddings = embedder.embed_batch(texts)

    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO documents (filename, source) VALUES (%s, %s) RETURNING id",
            (filename, source or file_path),
        )
        document_id = cur.fetchone()["id"]

        for chunk, embedding in zip(chunks, embeddings):
            cur.execute(
                """
                INSERT INTO chunks (document_id, chunk_index, content, token_count, embedding)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (document_id, chunk.index, chunk.content, chunk.token_count, embedding),
            )

    return document_id, len(chunks)

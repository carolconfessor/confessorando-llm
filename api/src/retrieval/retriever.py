from dataclasses import dataclass

import numpy as np

from src.database.connection import db_cursor
from src.embeddings.embedder import Embedder


@dataclass
class SearchResult:
    chunk_id: int
    document_id: int
    filename: str
    chunk_index: int
    content: str
    similarity: float


class Retriever:
    def __init__(self):
        self.embedder = Embedder()

    def search(self, query: str, n_results: int = 5) -> list[SearchResult]:
        query_embedding = self.embedder.embed(query)

        with db_cursor() as cur:
            cur.execute(
                """
                SELECT
                    c.id            AS chunk_id,
                    c.document_id,
                    d.filename,
                    c.chunk_index,
                    c.content,
                    1 - (c.embedding <=> %s::vector) AS similarity
                FROM chunks c
                JOIN documents d ON d.id = c.document_id
                ORDER BY c.embedding <=> %s::vector
                LIMIT %s
                """,
                (query_embedding, query_embedding, n_results),
            )
            rows = cur.fetchall()

        return [
            SearchResult(
                chunk_id=row["chunk_id"],
                document_id=row["document_id"],
                filename=row["filename"],
                chunk_index=row["chunk_index"],
                content=row["content"],
                similarity=float(row["similarity"]),
            )
            for row in rows
        ]

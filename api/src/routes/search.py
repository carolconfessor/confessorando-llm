from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.retrieval.retriever import Retriever

router = APIRouter(prefix="/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str
    n_results: int = Field(default=5, ge=1, le=20)


class SearchResultItem(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    chunk_index: int
    content: str
    similarity: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]


@router.post("", response_model=SearchResponse)
def search(body: SearchRequest):
    retriever = Retriever()
    results = retriever.search(body.query, n_results=body.n_results)
    return SearchResponse(
        query=body.query,
        results=[
            SearchResultItem(
                chunk_id=r.chunk_id,
                document_id=r.document_id,
                filename=r.filename,
                chunk_index=r.chunk_index,
                content=r.content,
                similarity=r.similarity,
            )
            for r in results
        ],
    )

import os
import shutil
import tempfile

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from src.pipeline.ingestion import ingest

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class IngestResponse(BaseModel):
    document_id: int
    filename: str
    chunks_created: int


@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        document_id, chunks_created = ingest(tmp_path, source=file.filename)
    finally:
        os.unlink(tmp_path)

    return IngestResponse(
        document_id=document_id,
        filename=file.filename or "",
        chunks_created=chunks_created,
    )

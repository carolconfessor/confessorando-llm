from dataclasses import dataclass
import tiktoken
from src.config import config


@dataclass
class Chunk:
    index: int
    content: str
    token_count: int


class Chunker:
    def __init__(
        self,
        chunk_size: int = config.CHUNK_SIZE,
        chunk_overlap: int = config.CHUNK_OVERLAP,
        model: str = "cl100k_base",
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoder = tiktoken.get_encoding(model)

    def chunk(self, text: str) -> list[Chunk]:
        tokens = self.encoder.encode(text)
        chunks: list[Chunk] = []
        start = 0
        index = 0

        while start < len(tokens):
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            content = self.encoder.decode(chunk_tokens)
            chunks.append(Chunk(index=index, content=content, token_count=len(chunk_tokens)))
            index += 1
            start += self.chunk_size - self.chunk_overlap

        return chunks

"""Divide páginas em trechos que guardam a posição exata no texto original.

Invariante usada na verificação de citações: `page[chunk.start:chunk.end] == chunk.text`.
"""

from dataclasses import dataclass

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


@dataclass(frozen=True)
class Chunk:
    page: int
    start: int
    end: int
    text: str


def split_pages(pages: list[str]) -> list[Chunk]:
    return [chunk for number, text in enumerate(pages, 1) for chunk in _split_page(number, text)]


def _split_page(page: int, text: str) -> list[Chunk]:
    chunks = []
    start = _skip_whitespace(text, 0)
    while start < len(text):
        end = _find_end(text, start)
        chunk_text = text[start:end].rstrip()
        chunks.append(Chunk(page, start, start + len(chunk_text), chunk_text))
        if end == len(text):
            break
        start = _skip_whitespace(text, _find_overlap_start(text, end))
    return chunks


def _find_end(text: str, start: int) -> int:
    """Corta no último parágrafo, linha ou espaço da segunda metade do trecho."""
    limit = start + CHUNK_SIZE
    if limit >= len(text):
        return len(text)
    for separator in ("\n\n", "\n", " "):
        position = text.rfind(separator, start + CHUNK_SIZE // 2, limit)
        if position != -1:
            return position
    return limit


def _find_overlap_start(text: str, end: int) -> int:
    """Recua para repetir o contexto, sem começar no meio de uma palavra."""
    start = end - CHUNK_OVERLAP
    space = text.find(" ", start, end)
    return start if space == -1 else space


def _skip_whitespace(text: str, position: int) -> int:
    while position < len(text) and text[position].isspace():
        position += 1
    return position

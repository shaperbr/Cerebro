import sqlite3
from dataclasses import dataclass

from app.services.chunking import Chunk

SELECT_DOCUMENTS = """
    SELECT id, filename, created_at,
        (SELECT COUNT(*) FROM pages WHERE document_id = documents.id) AS page_count,
        (SELECT COUNT(*) FROM chunks WHERE document_id = documents.id) AS chunk_count
    FROM documents
"""


@dataclass(frozen=True)
class Document:
    id: int
    filename: str
    created_at: str
    page_count: int
    chunk_count: int


class DuplicateDocumentError(Exception):
    pass


class DocumentRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def add(
        self, filename: str, content_hash: str, pages: list[str], chunks: list[Chunk]
    ) -> Document:
        with self._connection:
            document_id = self._insert_document(filename, content_hash)
            self._connection.executemany(
                "INSERT INTO pages (document_id, number, text) VALUES (?, ?, ?)",
                [(document_id, number, text) for number, text in enumerate(pages, 1)],
            )
            self._connection.executemany(
                """
                INSERT INTO chunks (document_id, page_number, start_offset, end_offset, text)
                VALUES (?, ?, ?, ?, ?)
                """,
                [(document_id, c.page, c.start, c.end, c.text) for c in chunks],
            )
        row = self._connection.execute(
            f"{SELECT_DOCUMENTS} WHERE id = ?", (document_id,)
        ).fetchone()
        return Document(**row)

    def list_all(self) -> list[Document]:
        rows = self._connection.execute(f"{SELECT_DOCUMENTS} ORDER BY id DESC")
        return [Document(**row) for row in rows]

    def delete(self, document_id: int) -> bool:
        with self._connection:
            cursor = self._connection.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        return cursor.rowcount > 0

    def _insert_document(self, filename: str, content_hash: str) -> int:
        try:
            cursor = self._connection.execute(
                "INSERT INTO documents (filename, content_hash) VALUES (?, ?)",
                (filename, content_hash),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateDocumentError("Este documento já foi adicionado") from error
        return cursor.lastrowid

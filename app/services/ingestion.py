from hashlib import sha256

from app.services.chunking import split_pages
from app.services.parsing import parse_pages
from app.storage.document_repository import Document, DocumentRepository


def ingest(filename: str, content: bytes, documents: DocumentRepository) -> Document:
    pages = parse_pages(filename, content)
    return documents.add(filename, sha256(content).hexdigest(), pages, split_pages(pages))

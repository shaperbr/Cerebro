"""Extrai o texto de cada formato suportado, uma string por página."""

from io import BytesIO
from pathlib import PurePath

from pypdf import PdfReader
from pypdf.errors import PyPdfError


class UnsupportedFormatError(Exception):
    pass


class UnreadableDocumentError(Exception):
    pass


def parse_pages(filename: str, content: bytes) -> list[str]:
    extension = PurePath(filename).suffix.lower()
    parser = PARSERS.get(extension)
    if parser is None:
        raise UnsupportedFormatError(f"Formato não suportado. Use: {', '.join(PARSERS)}")

    pages = parser(content)
    if not any(page.strip() for page in pages):
        raise UnreadableDocumentError("O documento não tem texto selecionável")
    return pages


def _parse_text(content: bytes) -> list[str]:
    try:
        return [content.decode("utf-8-sig")]
    except UnicodeDecodeError as error:
        raise UnreadableDocumentError("O arquivo de texto precisa estar em UTF-8") from error


def _parse_pdf(content: bytes) -> list[str]:
    try:
        pages = [page.extract_text() for page in PdfReader(BytesIO(content)).pages]
    except PyPdfError as error:
        raise UnreadableDocumentError("PDF corrompido ou protegido por senha") from error
    # Alguns PDFs geram surrogates soltos, que o SQLite não consegue gravar.
    return [page.encode("utf-8", "replace").decode("utf-8") for page in pages]


PARSERS = {".pdf": _parse_pdf, ".md": _parse_text, ".txt": _parse_text}

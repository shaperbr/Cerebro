import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.routes import documents
from tests.pdf_factory import build_pdf


def upload(client: TestClient, filename: str, content: bytes) -> Response:
    return client.post("/documents", files={"file": (filename, content)})


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("filename", ["notas.md", "notas.txt", "NOTAS.TXT"])
def test_upload_text(client: TestClient, filename: str) -> None:
    response = upload(client, filename, "Rescisão em 30 dias.".encode())

    assert response.status_code == 201
    assert response.json()["chunk_count"] == 1
    assert client.get("/documents").json() == [response.json()]


def test_upload_pdf_keeps_page_numbers(client: TestClient, database_path: Path) -> None:
    response = upload(client, "contrato.pdf", build_pdf("Primeira", "Prazo de 30 dias"))

    assert response.status_code == 201
    assert response.json()["page_count"] == 2
    with closing(sqlite3.connect(database_path)) as connection:
        rows = connection.execute("SELECT page_number, text FROM chunks ORDER BY id").fetchall()
    assert rows == [(1, "Primeira"), (2, "Prazo de 30 dias")]


@pytest.mark.parametrize(
    ("filename", "content", "status"),
    [
        ("foto.png", b"abc", 415),
        ("sem_extensao", b"abc", 415),
        ("vazio.txt", b"  ", 422),
        ("latin1.txt", "ação".encode("latin-1"), 422),
        ("quebrado.pdf", b"isto nao e um pdf", 422),
        ("vazio.pdf", b"", 422),
        ("escaneado.pdf", build_pdf(""), 422),
        ("senha.pdf", build_pdf("segredo", password="123"), 422),
    ],
)
def test_rejects_invalid_files(
    client: TestClient, filename: str, content: bytes, status: int
) -> None:
    assert upload(client, filename, content).status_code == status
    assert client.get("/documents").json() == []


def test_rejects_duplicate_content(client: TestClient) -> None:
    upload(client, "a.txt", b"mesmo texto")

    assert upload(client, "b.txt", b"mesmo texto").status_code == 409
    assert len(client.get("/documents").json()) == 1


def test_rejects_files_above_the_limit(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(documents, "MAX_UPLOAD_BYTES", 5)

    assert upload(client, "grande.txt", b"123456").status_code == 413


def test_delete_removes_document_pages_and_chunks(client: TestClient, database_path: Path) -> None:
    document_id = upload(client, "a.txt", b"texto").json()["id"]

    assert client.delete(f"/documents/{document_id}").status_code == 204
    assert client.delete(f"/documents/{document_id}").status_code == 404
    with closing(sqlite3.connect(database_path)) as connection:
        for table in ("documents", "pages", "chunks"):
            assert connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone() == (0,)


def test_rejects_unknown_hosts(client: TestClient) -> None:
    assert client.get("/documents", headers={"host": "malicioso.com"}).status_code == 400

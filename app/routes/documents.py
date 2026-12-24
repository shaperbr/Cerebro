from fastapi import APIRouter, HTTPException, UploadFile, status

from app.config import MAX_UPLOAD_BYTES
from app.routes.dependencies import Documents
from app.services.ingestion import ingest
from app.services.parsing import UnreadableDocumentError, UnsupportedFormatError
from app.storage.document_repository import Document, DuplicateDocumentError

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", status_code=status.HTTP_201_CREATED)
def upload_document(file: UploadFile, documents: Documents) -> Document:
    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Arquivo acima do limite de 50 MB")
    try:
        return ingest(file.filename or "", content, documents)
    except UnsupportedFormatError as error:
        raise HTTPException(415, str(error)) from error
    except UnreadableDocumentError as error:
        raise HTTPException(422, str(error)) from error
    except DuplicateDocumentError as error:
        raise HTTPException(409, str(error)) from error


@router.get("")
def list_documents(documents: Documents) -> list[Document]:
    return documents.list_all()


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, documents: Documents) -> None:
    if not documents.delete(document_id):
        raise HTTPException(404, "Documento não encontrado")

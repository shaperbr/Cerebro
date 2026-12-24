from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request

from app.storage.database import connect
from app.storage.document_repository import DocumentRepository


def get_document_repository(request: Request) -> Iterator[DocumentRepository]:
    connection = connect(request.app.state.database_path)
    try:
        yield DocumentRepository(connection)
    finally:
        connection.close()


Documents = Annotated[DocumentRepository, Depends(get_document_repository)]

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import DATABASE_PATH
from app.routes import documents, health
from app.storage.database import initialize


def create_app(database_path: Path = DATABASE_PATH) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        initialize(database_path)
        yield

    app = FastAPI(title="Cerebro", lifespan=lifespan)
    app.state.database_path = database_path
    # Impede que um site externo leia os documentos via DNS rebinding.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
    app.include_router(health.router)
    app.include_router(documents.router)
    return app


app = create_app()

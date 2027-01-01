from contextlib import asynccontextmanager

from app.api.v1 import router_v1
from app.core.logging import setup_logging
from app.database import engine
from app.exception_handlers import register_exception_handlers
from app.providers.implementations import GeminiEmbeddingProvider
from app.providers.implementations.gemini_provider import GeminiProvider
from app.services.implementation import DogDetectionService
from fastapi import FastAPI

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    gemini_provider = GeminiProvider()
    embedding_provider = GeminiEmbeddingProvider()
    dog_detection_service = DogDetectionService()

    app.state.gemini_provider = gemini_provider
    app.state.embedding_provider = embedding_provider
    app.state.dog_detection_service = dog_detection_service

    try:
        yield

    finally:
        await gemini_provider.close()
        await embedding_provider.close()
        await engine.dispose()


app = FastAPI(
    title="Dog Territory AI Service",
    description="AI capabilities for Dog Territory",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(router_v1)

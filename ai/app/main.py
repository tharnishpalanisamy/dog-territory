from contextlib import asynccontextmanager

from app.api.v1 import router_v1
from app.core.logging import setup_logging
from app.exception_handlers import register_exception_handlers
from app.providers.implementations.gemini_provider import GeminiProvider
from app.services.implementation import ChatService
from fastapi import FastAPI

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    provider = GeminiProvider()

    app.state.chat_service = ChatService(provider)

    try:
        yield

    finally:
        await provider.close()


app = FastAPI(
    title="Dog Territory AI Service",
    description="AI capabilities for Dog Territory",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(router_v1)

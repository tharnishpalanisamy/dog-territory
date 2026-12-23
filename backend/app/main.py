import logging
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1 import router_v1
from app.core import limiter, setup_logging
from app.core.config import setting
from app.exception_handlers import register_exception_handlers
from app.middleware import log_requests

logger = logging.getLogger(__name__)


setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.ai_client = httpx.AsyncClient(
        base_url=setting.AI_SERVICE_BASE_URL,
        timeout=httpx.Timeout(
            setting.AI_SERVICE_TIMEOUT,
            connect=5.0,
        ),
    )

    try:
        yield
    finally:
        await app.state.ai_client.aclose()


origins = setting.CORS_ORIGINS


api = FastAPI(lifespan=lifespan)


@api.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}


Path("uploads/images").mkdir(parents=True, exist_ok=True)
Path("uploads/dog_creation").mkdir(parents=True, exist_ok=True)
api.mount("/uploads/images", StaticFiles(directory="uploads/images"), name="images")
api.mount(
    "/uploads/dog_creation",
    StaticFiles(directory="uploads/dog_creation"),
    name="dog-creation-uploads",
)
api.state.limiter = limiter

api.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

# CORS must wrap request logging and exception handling so error responses
# also receive the appropriate Access-Control-Allow-Origin header.
api.middleware("http")(log_requests)
api.include_router(router_v1)

register_exception_handlers(api)

api.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app = api

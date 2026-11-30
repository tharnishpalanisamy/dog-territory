import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1 import router_v1
from app.core import limiter, setup_logging
from app.exception_handlers import register_exception_handlers
from app.middleware import log_requests

logger = logging.getLogger(__name__)


setup_logging()

origins = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
]


app = FastAPI()
Path("uploads/images").mkdir(parents=True, exist_ok=True)
app.mount("/uploads/images", StaticFiles(directory="uploads/images"), name="medical-images")
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

# Register custom middleware first
app.middleware("http")(log_requests)

# Register CORS after custom middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_v1)

register_exception_handlers(app)

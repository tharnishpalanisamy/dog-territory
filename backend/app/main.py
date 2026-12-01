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


api = FastAPI()
Path("uploads/images").mkdir(parents=True, exist_ok=True)
Path("uploads/dog_creation").mkdir(parents=True, exist_ok=True)
api.mount("/uploads/images", StaticFiles(directory="uploads/images"), name="medical-images")
api.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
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

# Wrap the complete FastAPI application so even unhandled 500 responses get
# CORS headers (Starlette's internal error middleware otherwise sits outside
# middleware registered with add_middleware).
app = CORSMiddleware(
    app=api,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

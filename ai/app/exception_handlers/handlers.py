import logging

from app.core.exceptions import (
    AIProviderError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    AIRateLimitError,
)
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


async def ai_provider_exception_handler(
    request: Request,
    exc: AIProviderError,
) -> JSONResponse:

    if isinstance(exc, AIRateLimitError):
        status_code = 429
        detail = "AI service rate limit exceeded. Try again later."

    elif isinstance(exc, AIProviderUnavailableError):
        status_code = 503
        detail = "AI provider is temporarily unavailable."

    elif isinstance(exc, AIProviderTimeoutError):
        status_code = 504
        detail = "AI provider request timed out."

    else:
        status_code = 502
        detail = "AI provider request failed."

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": detail,
        },
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    logger.exception(
        "Unhandled exception | Path: %s | Method: %s",
        request.url.path,
        request.method,
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected internal server error occurred."},
    )


def register_exception_handlers(app: FastAPI) -> None:

    app.add_exception_handler(
        AIProviderError,
        ai_provider_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unhandled_exception_handler,
    )

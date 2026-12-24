import hmac
from typing import Annotated

from app.core import settings
from fastapi import Header, HTTPException, status


async def verify_internal_service(
    token: Annotated[
        str | None,
        Header(alias="X-Internal-Service-Token"),
    ] = None,
) -> None:

    if token is None or not hmac.compare_digest(
        token,
        settings.ai_service_secret.get_secret_value() ,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid internal service credentials",
        )

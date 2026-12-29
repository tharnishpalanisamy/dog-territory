import logging

import httpx

from app.core.config import setting
from app.exceptions import (
    AIServiceBadResponseException,
    AIServiceTimeoutException,
    AIServiceUnavailableException,
)

logger = logging.getLogger(__name__)


class AIServiceClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def chat(self, chat_request) -> dict:

        try:
            response = await self.client.post(
                "/api/v1/chat/",
                json=chat_request.model_dump(),
                headers={
                    "X-Internal-Service-Token": setting.AI_SERVICE_SECRET.get_secret_value()
                },
            )

            response.raise_for_status()

        except httpx.TimeoutException as exc:
            logger.error("AI service request timed out")
            raise AIServiceTimeoutException() from exc

        except httpx.ConnectError as exc:
            logger.error("Could not connect to AI service")
            raise AIServiceUnavailableException() from exc

        except httpx.HTTPStatusError as exc:
            logger.error(
                "AI service returned HTTP %s",
                exc.response.status_code,
            )

            if exc.response.status_code == 503:
                raise AIServiceUnavailableException() from exc

            if exc.response.status_code == 504:
                raise AIServiceTimeoutException() from exc

            raise AIServiceBadResponseException() from exc

        except httpx.RequestError as exc:
            logger.error("AI service communication failed: %s", type(exc).__name__)
            raise AIServiceUnavailableException() from exc

        try:
            data = response.json()

            if (
                not isinstance(data, dict)
                or not isinstance(data.get("response"), str)
                or not isinstance(data.get("model"), str)
                or not isinstance(data.get("sources"), list)
            ):
                raise AIServiceBadResponseException()

            return data

        except ValueError as exc:
            raise AIServiceBadResponseException() from exc

import httpx


class AIServiceClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def chat(self, message: str) -> dict:
        response = await self.client.post(
            "/api/v1/chat",
            json={"message": message},
        )

        response.raise_for_status()

        return response.json()

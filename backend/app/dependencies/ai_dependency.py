import httpx
from fastapi import Request


def get_ai_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.ai_client

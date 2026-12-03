from typing import Protocol


class LLMProvider(Protocol):
    async def generate_response(self, prompt: str) -> str: ...

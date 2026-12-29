from typing import Literal

from pydantic import BaseModel, Field, field_validator


class HistoricalMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=10000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    history: list[HistoricalMessage] = Field(default_factory=list)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        if value.strip() == "":
            raise ValueError("Message Cannot be empty")
        return value.strip()


class ChatSource(BaseModel):
    document: str
    category: str


class ChatResponse(BaseModel):
    response: str
    model: str
    sources: list[ChatSource] = Field(default_factory=list)

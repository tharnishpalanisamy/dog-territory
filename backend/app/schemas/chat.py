from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatHistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    history: list[ChatHistoryMessage] = Field(default_factory=list)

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

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)

    @field_validator("message")
    @classmethod
    def strip_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty")
        return value


class ChatSource(BaseModel):
    source_id: str
    document: str
    category: str
    page: int | None = None
    chunk_id: str
    relevance: float = Field(ge=0.0, le=1.0)


class ChatResponse(BaseModel):
    response: str
    model: str
    sources: list[ChatSource] = Field(default_factory=list)

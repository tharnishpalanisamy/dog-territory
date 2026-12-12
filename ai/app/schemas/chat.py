from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ChatSource(BaseModel):
    document: str
    category: str
    page: int | None = None
    chunk_id: str
    relevance: float = Field(ge=0.0, le=1.0)


class ChatResponse(BaseModel):
    response: str
    model: str
    sources: list[ChatSource] = Field(default_factory=list)

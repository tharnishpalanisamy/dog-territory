from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.chat import ChatSource


class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class ConversationMessageResponse(BaseModel):
    id: UUID
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
    sources: list[ChatSource] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ConversationSendResponse(BaseModel):
    conversation_id: UUID
    user_message: ConversationMessageResponse
    assistant_message: ConversationMessageResponse


class MessageFilters(BaseModel):
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
    order: str = Field(default="asc", min_length=3, max_length=4)

    @field_validator("order")
    @classmethod
    def validate_order(cls, value: str) -> str:
        if value not in ("asc", "desc"):
            raise ValueError("Order should be either asc or desc")
        return value

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ConversationCreate(BaseModel):
    title: str = "New conversation"


class ConversationCreateResponse(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationFilters(BaseModel):
    skip: int = 0
    limit: int = 20


class ConversationUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=150)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        title = value.strip()
        if not title:
            raise ValueError("Conversation title cannot be empty")
        return title

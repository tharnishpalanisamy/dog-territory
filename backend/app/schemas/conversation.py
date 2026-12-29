from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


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
    title: str

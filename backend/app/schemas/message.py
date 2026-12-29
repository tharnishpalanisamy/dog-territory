from pydantic import BaseModel, Field, field_validator


class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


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

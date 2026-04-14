from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from app.schemas.user import UserResponse


class ArticleBase(BaseModel):
    title: str
    content: str


class ArticleCreate(BaseModel):
    title: str
    content: str


class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    created_at: datetime
    updated_at: datetime
    author: UserResponse

    model_config = {"from_attributes": True}

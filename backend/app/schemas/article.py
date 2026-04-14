from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.schemas.user import UserResponse

class ArticleBase(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)

class ArticleCreate(ArticleBase):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)

class ArticleUpdate(ArticleBase):
    pass

class AuthorResponse(BaseModel):
    id: int
    email: str

    model_config = {"from_attributes": True}

class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    author: AuthorResponse
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
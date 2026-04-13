from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ArticleBase(BaseModel):
    title: str
    content: str

class ArticleCreate(ArticleBase):
    pass

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class AuthorInfo(BaseModel):
    id: int
    email: str

    model_config = {"from_attributes": True}

class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    author: AuthorInfo
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

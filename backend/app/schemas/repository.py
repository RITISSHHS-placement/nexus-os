"""Repository schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RepositoryConnect(BaseModel):
    name: str
    url: str
    branch: str = "main"
    github_token: Optional[str] = None


class RepositoryResponse(BaseModel):
    id: int
    repository_id: str
    name: str
    full_name: Optional[str]
    url: Optional[str]
    branch: str
    description: Optional[str]
    languages: dict
    indexed: bool
    last_indexed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class RepositoryListResponse(BaseModel):
    repositories: list[RepositoryResponse]
    total: int

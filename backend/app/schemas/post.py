"""Post and Tag schemas for request/response validation."""
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field
from typing import Optional, List

from app.models.post import PostStatus
from app.schemas.user import UserPublic


class TagBase(BaseModel):
    """Base tag schema."""

    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=100)


class TagCreate(TagBase):
    """Schema for creating a new tag."""

    pass


class TagResponse(TagBase):
    """Schema for tag in API responses."""

    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class PostBase(BaseModel):
    """Base post schema with common fields."""

    title: str = Field(..., min_length=1, max_length=500)
    slug: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    excerpt: Optional[str] = Field(None, max_length=1000)


class PostCreate(PostBase):
    """Schema for creating a new post."""

    status: PostStatus = PostStatus.DRAFT
    tag_ids: Optional[List[UUID]] = Field(default_factory=list)


class PostUpdate(BaseModel):
    """Schema for updating a post."""

    title: Optional[str] = Field(None, min_length=1, max_length=500)
    slug: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = Field(None, min_length=1)
    excerpt: Optional[str] = Field(None, max_length=1000)
    status: Optional[PostStatus] = None
    tag_ids: Optional[List[UUID]] = None


class PostPublish(BaseModel):
    """Schema for publishing a post."""

    publish: bool = True


class PostInDB(PostBase):
    """Schema for post as stored in database."""

    id: UUID
    author_id: UUID
    status: PostStatus
    published_at: Optional[datetime]
    view_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PostResponse(PostInDB):
    """Schema for post in API responses (includes related data)."""

    author: UserPublic
    tags: List[TagResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


class PostListItem(BaseModel):
    """Schema for post in list view (abbreviated)."""

    id: UUID
    title: str
    slug: str
    excerpt: Optional[str]
    status: PostStatus
    published_at: Optional[datetime]
    view_count: int
    created_at: datetime
    author: UserPublic
    tags: List[TagResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    """Schema for paginated post list response."""

    posts: List[PostListItem]
    total: int
    page: int
    page_size: int
    total_pages: int

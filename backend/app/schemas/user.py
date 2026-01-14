"""User schemas for request/response validation."""
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

from app.models.user import UserRole


class UserBase(BaseModel):
    """Base user schema with common fields."""

    email: EmailStr
    display_name: str = Field(..., min_length=1, max_length=100)


class UserCreate(UserBase):
    """Schema for creating a new user."""

    auth_provider_id: str = Field(..., min_length=1)
    role: UserRole = UserRole.READER


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    display_name: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[UserRole] = None


class UserInDB(UserBase):
    """Schema for user as stored in database."""

    id: UUID
    auth_provider_id: str
    role: UserRole
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserResponse(UserInDB):
    """Schema for user in API responses."""

    pass


class UserPublic(BaseModel):
    """Public user information (for displaying authors, etc.)."""

    id: UUID
    display_name: str
    role: UserRole

    class Config:
        from_attributes = True

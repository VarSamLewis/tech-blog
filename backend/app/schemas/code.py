"""Code snippet and execution schemas for request/response validation."""
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field
from typing import Optional, List

from app.models.code_snippet import ExecutionType, CodeLanguage
from app.models.execution_log import ExecutionStatus


class CodeSnippetBase(BaseModel):
    """Base code snippet schema."""

    language: CodeLanguage
    code: str = Field(..., min_length=1)
    execution_type: ExecutionType
    is_editable: bool = True
    is_executable: bool = True
    position: int = Field(..., ge=0)


class CodeSnippetCreate(CodeSnippetBase):
    """Schema for creating a new code snippet."""

    post_id: UUID


class CodeSnippetUpdate(BaseModel):
    """Schema for updating a code snippet."""

    language: Optional[CodeLanguage] = None
    code: Optional[str] = Field(None, min_length=1)
    execution_type: Optional[ExecutionType] = None
    is_editable: Optional[bool] = None
    is_executable: Optional[bool] = None
    position: Optional[int] = Field(None, ge=0)


class CodeSnippetResponse(CodeSnippetBase):
    """Schema for code snippet in API responses."""

    id: UUID
    post_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ExecuteCodeRequest(BaseModel):
    """Schema for code execution request."""

    code: str = Field(..., min_length=1, max_length=10000)
    language: CodeLanguage
    snippet_id: Optional[UUID] = None


class ExecuteCodeResponse(BaseModel):
    """Schema for code execution response."""

    output: Optional[str] = None
    error: Optional[str] = None
    execution_time_ms: int
    status: ExecutionStatus


class ExecutionLogResponse(BaseModel):
    """Schema for execution log in API responses."""

    id: UUID
    snippet_id: Optional[UUID]
    user_id: Optional[UUID]
    ip_address: str
    code_executed: str
    output: Optional[str]
    error: Optional[str]
    execution_time_ms: int
    status: ExecutionStatus
    created_at: datetime

    class Config:
        from_attributes = True


class ExecutionHistoryResponse(BaseModel):
    """Schema for execution history response."""

    executions: List[ExecutionLogResponse]
    total: int
    page: int
    page_size: int


class RateLimitStatus(BaseModel):
    """Schema for rate limit status response."""

    executions_per_minute: int
    executions_per_hour: int
    executions_per_day: int
    remaining_minute: int
    remaining_hour: int
    remaining_day: int
    reset_minute: Optional[datetime]
    reset_hour: Optional[datetime]
    reset_day: Optional[datetime]

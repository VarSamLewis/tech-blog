"""Execution log model."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class ExecutionStatus(str, enum.Enum):
    """Execution status enumeration."""
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"


class ExecutionLog(Base):
    """Log of code execution events."""

    __tablename__ = "execution_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snippet_id = Column(UUID(as_uuid=True), ForeignKey("code_snippets.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    ip_address = Column(String(45), nullable=False)  # IPv6 support
    code_executed = Column(Text, nullable=False)
    output = Column(Text)
    error = Column(Text)
    execution_time_ms = Column(Integer, nullable=False)
    status = Column(Enum(ExecutionStatus), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    snippet = relationship("CodeSnippet", back_populates="execution_logs")
    user = relationship("User", back_populates="execution_logs")

    def __repr__(self):
        return f"<ExecutionLog {self.status} by {self.user_id or self.ip_address}>"

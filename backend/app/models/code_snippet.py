"""Code snippet model."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean, Integer, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class ExecutionType(str, enum.Enum):
    """Code execution type enumeration."""
    CLIENT = "client"
    SERVER = "server"


class CodeLanguage(str, enum.Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    HTML = "html"
    CSS = "css"


class CodeSnippet(Base):
    """Code snippet model embedded in blog posts."""

    __tablename__ = "code_snippets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    post_id = Column(UUID(as_uuid=True), ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    language = Column(Enum(CodeLanguage), nullable=False)
    code = Column(Text, nullable=False)
    execution_type = Column(Enum(ExecutionType), nullable=False)
    is_editable = Column(Boolean, default=True, nullable=False)
    is_executable = Column(Boolean, default=True, nullable=False)
    position = Column(Integer, nullable=False)  # Order within the post
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    post = relationship("Post", back_populates="code_snippets")
    execution_logs = relationship("ExecutionLog", back_populates="snippet", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CodeSnippet {self.language} in post {self.post_id}>"

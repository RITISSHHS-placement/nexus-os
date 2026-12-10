"""ToolCall model."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class ToolCall(Base):
    __tablename__ = "tool_calls"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tool_call_id = Column(String(36), unique=True, nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    tool_name = Column(String(255), nullable=False)
    parameters = Column(JSON, default=dict)
    risk_level = Column(String(20), nullable=False, default="LOW")
    approved = Column(Boolean, nullable=False, default=False)
    approval_id = Column(String(36))
    result = Column(Text)
    error = Column(Text)
    success = Column(Boolean, default=False)
    execution_time_ms = Column(Integer)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    task = relationship("Task", back_populates="tool_calls")

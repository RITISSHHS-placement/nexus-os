"""Task model."""
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.schema import Table, Column as SAColumn

from app.core.database import Base

# Many-to-many dependency table
task_dependencies = Table(
    "task_dependencies",
    Base.metadata,
    SAColumn("task_id", Integer, ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True),
    SAColumn("depends_on_id", Integer, ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True),
)


class TaskStatus(str, enum.Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(36), unique=True, nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(20), nullable=False, default=TaskStatus.PENDING.value)
    risk_level = Column(String(20), default="LOW")
    assigned_agent_type = Column(String(50))
    assigned_agent_run_id = Column(String(36))
    sequence_order = Column(Integer, default=0)
    input_ = Column("input", JSON, default=dict)
    output_ = Column("output", JSON, default=dict)
    result = Column(Text)
    error = Column(Text)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    mission = relationship("Mission", back_populates="tasks")
    dependencies = relationship(
        "Task", secondary=task_dependencies,
        primaryjoin=id == task_dependencies.c.task_id,
        secondaryjoin=id == task_dependencies.c.depends_on_id,
        lazy="selectin",
    )
    tool_calls = relationship("ToolCall", back_populates="task", lazy="selectin", cascade="all, delete-orphan")

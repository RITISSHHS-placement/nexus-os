"""Mission model."""
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class MissionStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PLANNING = "PLANNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class RiskLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Mission(Base):
    __tablename__ = "missions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    mission_id = Column(String(36), unique=True, nullable=False, index=True)
    objective = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default=MissionStatus.DRAFT.value)
    risk_level = Column(String(20), nullable=False, default=RiskLevel.LOW.value)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    requires_approval = Column(Boolean, nullable=False, default=False)
    plan = Column(Text)
    final_report = Column(Text)
    total_tasks = Column(Integer, default=0)
    completed_tasks = Column(Integer, default=0)
    failed_tasks = Column(Integer, default=0)
    metadata_ = Column("metadata", JSON, default=dict)
    repository_id = Column(Integer, ForeignKey("repositories.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    created_by_user = relationship("User", back_populates="missions", lazy="selectin")
    tasks = relationship("Task", back_populates="mission", lazy="selectin", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="mission", lazy="selectin", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="mission", lazy="selectin", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="mission", lazy="selectin", cascade="all, delete-orphan")
    repository = relationship("Repository", back_populates="missions", lazy="selectin")

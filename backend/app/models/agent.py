"""Agent model."""
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text

from app.core.database import Base


class AgentType(str, enum.Enum):
    PLANNER = "PLANNER"
    RESEARCH = "RESEARCH"
    CODE = "CODE"
    SECURITY = "SECURITY"
    TESTING = "TESTING"
    DEVOPS = "DEVOPS"
    MONITORING = "MONITORING"


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(String(36), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    description = Column(Text)
    enabled = Column(Boolean, nullable=False, default=True)
    max_risk_level = Column(String(20), default="MEDIUM")
    capabilities = Column(Text)
    configuration = Column(Text)
    total_runs = Column(Integer, default=0)
    successful_runs = Column(Integer, default=0)
    failed_runs = Column(Integer, default=0)
    avg_execution_time_ms = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

"""Artifact, AuditLog, SecurityFinding, Deployment, Incident models."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    artifact_id = Column(String(36), unique=True, nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    type = Column(String(100), nullable=False)
    content = Column(Text)
    file_path = Column(String(1024))
    mime_type = Column(String(255))
    metadata_ = Column("metadata", JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    mission = relationship("Mission", back_populates="artifacts")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(36), unique=True, nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"), nullable=True)
    event_type = Column(String(100), nullable=False)
    actor = Column(String(255))
    description = Column(Text)
    details = Column(JSON, default=dict)
    severity = Column(String(20), default="INFO")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    mission = relationship("Mission", back_populates="audit_logs")


class SecurityFinding(Base):
    __tablename__ = "security_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    finding_id = Column(String(36), unique=True, nullable=False, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    severity = Column(String(20), nullable=False)
    category = Column(String(100), nullable=False)
    confidence = Column(String(20))
    file_path = Column(String(1024))
    line_number = Column(Integer)
    evidence = Column(Text)
    recommendation = Column(Text)
    status = Column(String(50), default="OPEN")
    verification = Column(String(50))
    scanner = Column(String(100))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    deployment_id = Column(String(36), unique=True, nullable=False, index=True)
    mission_id = Column(Integer, ForeignKey("missions.id"))
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    status = Column(String(30), nullable=False, default="PENDING")
    environment = Column(String(50), nullable=False, default="sandbox")
    image_tag = Column(String(255))
    namespace = Column(String(100))
    health_check_url = Column(String(1024))
    rollback_available = Column(Boolean, default=False)
    logs = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(String(36), unique=True, nullable=False, index=True)
    deployment_id = Column(Integer, ForeignKey("deployments.id"))
    mission_id = Column(Integer, ForeignKey("missions.id"))
    severity = Column(String(20), nullable=False)
    status = Column(String(30), nullable=False, default="DETECTED")
    title = Column(String(512), nullable=False)
    description = Column(Text)
    root_cause_analysis = Column(Text)
    remediation = Column(Text)
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    resolved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

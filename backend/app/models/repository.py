"""Repository model."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Repository(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_id = Column(String(36), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    full_name = Column(String(512))
    url = Column(String(1024))
    branch = Column(String(100), default="main")
    description = Column(Text)
    metadata_ = Column("metadata", JSON, default=dict)
    languages = Column(JSON, default=dict)
    architecture_map = Column(JSON, default=dict)
    clone_path = Column(String(1024))
    indexed = Column(Boolean, default=False)
    last_indexed_at = Column(DateTime(timezone=True))
    connected_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    missions = relationship("Mission", back_populates="repository", lazy="selectin")

"""Mission schemas."""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class MissionCreate(BaseModel):
    objective: str
    repository_id: Optional[int] = None


class MissionResponse(BaseModel):
    id: int
    mission_id: str
    objective: str
    status: str
    risk_level: str
    requires_approval: bool
    plan: Optional[str]
    final_report: Optional[str]
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MissionListResponse(BaseModel):
    missions: list[MissionResponse]
    total: int


class TaskResponse(BaseModel):
    id: int
    task_id: str
    name: str
    description: Optional[str]
    status: str
    assigned_agent_type: Optional[str]
    sequence_order: int
    result: Optional[str]
    error: Optional[str]
    retry_count: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class MissionFileResponse(BaseModel):
    mission_id: str
    files: list[dict]
    total: int

    class FileInfo(BaseModel):
        filename: str
        size: int
        mime_type: Optional[str] = None


class MissionEventResponse(BaseModel):
    event_id: str
    event_type: str
    data: dict
    mission_id: Optional[str]
    task_id: Optional[str]
    agent_id: Optional[str]
    timestamp: str

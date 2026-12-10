"""Agent schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AgentResponse(BaseModel):
    id: int
    agent_id: str
    name: str
    type: str
    description: Optional[str]
    enabled: bool
    max_risk_level: str
    total_runs: int
    successful_runs: int
    failed_runs: int
    avg_execution_time_ms: float
    created_at: datetime

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    agents: list[AgentResponse]
    total: int

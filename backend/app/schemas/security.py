"""Security and Approval schemas."""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class SecurityFindingResponse(BaseModel):
    id: int
    finding_id: str
    severity: str
    category: str
    confidence: Optional[str]
    file_path: Optional[str]
    line_number: Optional[int]
    evidence: Optional[str]
    recommendation: Optional[str]
    status: str
    scanner: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SecurityFindingsResponse(BaseModel):
    findings: list[SecurityFindingResponse]
    total: int


class ApprovalResponse(BaseModel):
    id: int
    approval_id: str
    status: str
    risk_level: str
    action_type: str
    action_description: str
    evidence: dict
    impact: dict
    requested_by: Optional[str]
    reviewed_by: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ApprovalAction(BaseModel):
    reviewed_by: str
    denial_reason: Optional[str] = None


class DeploymentResponse(BaseModel):
    id: int
    deployment_id: str
    status: str
    environment: str
    image_tag: Optional[str]
    namespace: Optional[str]
    rollback_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentResponse(BaseModel):
    id: int
    incident_id: str
    severity: str
    status: str
    title: str
    description: Optional[str]
    root_cause_analysis: Optional[str]
    remediation: Optional[str]
    detected_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

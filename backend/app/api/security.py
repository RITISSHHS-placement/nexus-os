"""Security and Approval endpoints."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.misc import SecurityFinding, Deployment, Incident
from app.models.approval import Approval
from app.schemas.security import (
    SecurityFindingResponse, SecurityFindingsResponse,
    ApprovalResponse, ApprovalAction,
    DeploymentResponse, IncidentResponse,
)
from app.core.events import event_bus, Event, EventTypes

router = APIRouter(prefix="/api", tags=["security"])


@router.get("/security/findings", response_model=SecurityFindingsResponse)
async def list_findings(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(SecurityFinding).order_by(SecurityFinding.created_at.desc()))
    findings = result.scalars().all()
    return SecurityFindingsResponse(findings=findings, total=len(findings))


@router.get("/deployments", response_model=list[DeploymentResponse])
async def list_deployments(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Deployment).order_by(Deployment.created_at.desc()))
    return result.scalars().all()


@router.get("/incidents", response_model=list[IncidentResponse])
async def list_incidents(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Incident).order_by(Incident.created_at.desc()))
    return result.scalars().all()


@router.get("/approvals", response_model=list[ApprovalResponse])
async def list_approvals(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Approval).where(Approval.status == "PENDING"))
    return result.scalars().all()


@router.post("/approvals/{approval_id}/approve", response_model=ApprovalResponse)
async def approve_action(approval_id: str, data: ApprovalAction,
                         db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Approval).where(Approval.approval_id == approval_id))
    approval = result.scalar_one_or_none()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != "PENDING":
        raise HTTPException(status_code=400, detail="Approval already resolved")

    approval.status = "APPROVED"
    approval.reviewed_by = data.reviewed_by
    approval.reviewed_at = datetime.now(timezone.utc)
    await db.flush()

    await event_bus.publish(Event(
        EventTypes.APPROVAL_GRANTED,
        {"approval_id": approval_id, "reviewed_by": data.reviewed_by},
    ))
    return approval


@router.post("/approvals/{approval_id}/deny", response_model=ApprovalResponse)
async def deny_action(approval_id: str, data: ApprovalAction,
                      db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Approval).where(Approval.approval_id == approval_id))
    approval = result.scalar_one_or_none()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")

    approval.status = "DENIED"
    approval.reviewed_by = data.reviewed_by
    approval.denial_reason = data.denial_reason
    approval.reviewed_at = datetime.now(timezone.utc)
    await db.flush()

    await event_bus.publish(Event(
        EventTypes.APPROVAL_DENIED,
        {"approval_id": approval_id, "denial_reason": data.denial_reason},
    ))
    return approval

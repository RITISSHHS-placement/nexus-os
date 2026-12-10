"""Agent endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.agent import Agent
from app.schemas.agent import AgentResponse, AgentListResponse

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.get("", response_model=AgentListResponse)
async def list_agents(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Agent).order_by(Agent.name))
    agents = result.scalars().all()
    return AgentListResponse(agents=agents, total=len(agents))

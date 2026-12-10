"""Repository endpoints."""
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.repository import Repository
from app.schemas.repository import RepositoryConnect, RepositoryResponse, RepositoryListResponse

router = APIRouter(prefix="/api/repositories", tags=["repositories"])


@router.post("/connect", response_model=RepositoryResponse)
async def connect_repository(data: RepositoryConnect, db: AsyncSession = Depends(get_db),
                             user=Depends(get_current_user)):
    repo = Repository(
        repository_id=str(uuid4()),
        name=data.name,
        full_name=data.name,
        url=data.url,
        branch=data.branch,
        connected_by_id=user.id,
    )
    db.add(repo)
    await db.flush()
    await db.refresh(repo)
    return repo


@router.get("", response_model=RepositoryListResponse)
async def list_repositories(db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(Repository).order_by(Repository.created_at.desc()))
    repos = result.scalars().all()
    return RepositoryListResponse(repositories=repos, total=len(repos))


@router.get("/{repository_id}", response_model=RepositoryResponse)
async def get_repository(repository_id: str, db: AsyncSession = Depends(get_db),
                         user=Depends(get_current_user)):
    result = await db.execute(select(Repository).where(Repository.repository_id == repository_id))
    repo = result.scalar_one_or_none()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo

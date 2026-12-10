"""Mission endpoints."""
import os
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user
from app.schemas.mission import MissionCreate, MissionResponse, MissionListResponse, TaskResponse, MissionFileResponse
from app.services.mission import (
    create_mission, get_mission, list_missions, start_mission,
    cancel_mission, complete_mission, create_task, list_tasks,
    get_mission_analysis,
)
from app.models.misc import Artifact

router = APIRouter(prefix="/api/missions", tags=["missions"])


@router.post("/suggest")
async def suggest(
    files: list[UploadFile] = File([]),
    objective: str = Form(""),
    user=Depends(get_current_user),
):
    """AI pre-flight: analyze uploaded files (before mission creation) and
    return questions to raise + all possible analyses. No mission is created."""
    from app.services.suggestions import generate_suggestions
    try:
        payloads = []
        for f in files[:12]:
            content = await f.read()
            payloads.append((f.filename or "unnamed", content, f.content_type or "application/octet-stream"))
        return generate_suggestions(objective or "", payloads)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Suggestion generation failed: {e}")


@router.post("", response_model=MissionResponse)
async def create(data: MissionCreate, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    mission = await create_mission(db, data.objective, user.id, data.repository_id)
    return mission


@router.get("", response_model=MissionListResponse)
async def list_all(offset: int = 0, limit: int = 50,
                   db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    missions, total = await list_missions(db, offset, limit)
    return MissionListResponse(missions=missions, total=total)


@router.get("/{mission_id}", response_model=MissionResponse)
async def get_one(mission_id: str, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    return mission


@router.post("/{mission_id}/start", response_model=MissionResponse)
async def start(mission_id: str, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    mission = await start_mission(db, mission)
    return mission


@router.post("/{mission_id}/cancel", response_model=MissionResponse)
async def cancel(mission_id: str, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    mission = await cancel_mission(db, mission)
    return mission


@router.post("/{mission_id}/complete", response_model=MissionResponse)
async def complete(mission_id: str, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    mission = await complete_mission(db, mission)
    return mission


@router.get("/{mission_id}/tasks", response_model=list[TaskResponse])
async def get_tasks(mission_id: str, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    tasks = await list_tasks(db, mission_id)
    return tasks


@router.post("/{mission_id}/files", response_model=MissionFileResponse)
async def upload_files(
    mission_id: str,
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """Upload files to a mission — stored as artifacts."""
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")

    uploaded = []
    upload_dir = os.path.join("/tmp", "nexus_uploads", mission_id)
    os.makedirs(upload_dir, exist_ok=True)

    for upload in files:
        content = await upload.read()
        file_path = os.path.join(upload_dir, upload.filename)
        with open(file_path, "wb") as f:
            f.write(content)

        # Only store text preview for text-based files; binary files get no content in DB
        mime = upload.content_type or "application/octet-stream"
        is_text = mime.startswith("text/") or mime in ("application/json", "application/javascript", "application/xml")
        text_preview = None
        if is_text:
            try:
                text_preview = content.decode("utf-8", errors="ignore")[:100000]
            except Exception:
                text_preview = None

        artifact = Artifact(
            artifact_id=str(uuid4()),
            mission_id=mission.id,
            name=upload.filename,
            description=f"Uploaded by {user.username}",
            type="FILE_UPLOAD",
            file_path=file_path,
            mime_type=mime,
            content=text_preview,
        )
        db.add(artifact)
        uploaded.append({
            "filename": upload.filename,
            "size": len(content),
            "mime_type": mime,
        })

    await db.flush()
    return MissionFileResponse(
        mission_id=mission_id,
        files=uploaded,
        total=len(uploaded),
    )


@router.get("/{mission_id}/files", response_model=list[MissionFileResponse.FileInfo])
async def list_files(
    mission_id: str,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    """List uploaded files for a mission."""
    mission = await get_mission(db, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")

    from sqlalchemy import select as sa_select
    result = await db.execute(
        sa_select(Artifact).where(Artifact.mission_id == mission.id, Artifact.type == "FILE_UPLOAD")
    )
    artifacts = result.scalars().all()
    results = []
    for a in artifacts:
        # Get actual file size from disk if available
        file_size = 0
        if a.file_path and os.path.exists(a.file_path):
            file_size = os.path.getsize(a.file_path)
        elif a.content:
            file_size = len(a.content)
        results.append(
            MissionFileResponse.FileInfo(
                filename=a.name,
                size=file_size,
                mime_type=a.mime_type,
            )
        )
    return results


@router.get("/{mission_id}/analysis")
async def get_analysis(mission_id: str, db: AsyncSession = Depends(get_db),
                       user=Depends(get_current_user)):
    """Get the full line-by-line analysis report for a mission."""
    analysis = await get_mission_analysis(db, mission_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found. Start the mission first.")
    return analysis

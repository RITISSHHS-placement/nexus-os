"""Mission service — CRUD and lifecycle operations with real analysis pipeline."""
import os
import json
from uuid import uuid4
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mission import Mission, MissionStatus
from app.models.task import Task, TaskStatus
from app.models.agent import Agent
from app.models.misc import Artifact
from app.core.events import event_bus, Event, EventTypes
from app.analyzer.pipeline import analyze_uploaded_files


async def create_mission(db: AsyncSession, objective: str, user_id: int,
                         repository_id: int = None) -> Mission:
    mission = Mission(
        mission_id=str(uuid4()),
        objective=objective,
        status=MissionStatus.DRAFT.value,
        created_by_id=user_id,
        repository_id=repository_id,
    )
    db.add(mission)
    await db.flush()
    await db.refresh(mission)

    await event_bus.publish(Event(
        EventTypes.MISSION_CREATED,
        {"mission_id": mission.mission_id, "objective": objective},
        mission_id=mission.mission_id,
    ))
    return mission


async def get_mission(db: AsyncSession, mission_id: str) -> Mission | None:
    result = await db.execute(select(Mission).where(Mission.mission_id == mission_id))
    return result.scalar_one_or_none()


async def list_missions(db: AsyncSession, offset: int = 0, limit: int = 50):
    count_q = select(func.count()).select_from(Mission)
    total = (await db.execute(count_q)).scalar()

    q = select(Mission).order_by(Mission.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(q)
    return result.scalars().all(), total


async def start_mission(db: AsyncSession, mission: Mission) -> Mission:
    """Start a mission — triggers the real analysis pipeline."""
    mission.status = MissionStatus.PLANNING.value
    await db.flush()

    # ── Step 1: Fetch all uploaded files (artifacts) ────────────────────────
    result = await db.execute(
        select(Artifact).where(
            Artifact.mission_id == mission.id,
            Artifact.type == "FILE_UPLOAD",
        )
    )
    artifacts = result.scalars().all()

    # ── Step 2: Run the analysis pipeline ───────────────────────────────────
    if artifacts:
        files_to_analyze = {}
        for artifact in artifacts:
            # Read content from DB if available, otherwise read from disk
            content = artifact.content
            if not content and artifact.file_path and os.path.exists(artifact.file_path):
                try:
                    with open(artifact.file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                except Exception:
                    content = None
            # Strip NUL/control bytes — PostgreSQL Text columns reject 0x00
            if content:
                content = content.replace("\x00", "")
            # Skip files that end up empty or can't be read as text
            if content:
                files_to_analyze[artifact.name] = content

        analysis_report = analyze_uploaded_files(files_to_analyze)

        # Store analysis result in the mission's metadata
        if not mission.metadata_:
            mission.metadata_ = {}
        mission.metadata_["analysis"] = analysis_report

        # Update total_tasks based on analysis
        mission.total_tasks = len(analysis_report.get("files", []))
        mission.completed_tasks = mission.total_tasks
    else:
        analysis_report = {"summary": "No files uploaded to analyze", "files": [], "total_findings": 0}
        if not mission.metadata_:
            mission.metadata_ = {}
        mission.metadata_["analysis"] = analysis_report

    # ── Step 3: Create tasks for each analyzed file ─────────────────────────
    analysis_files = analysis_report.get("files", [])
    for idx, file_data in enumerate(analysis_files):
        task = Task(
            task_id=str(uuid4()),
            mission_id=mission.id,
            name=f"Analyze {file_data.get('filename', 'unknown')}",
            description=f"Security scan, code quality analysis for {file_data.get('language', 'unknown')} file ({file_data.get('line_count', 0)} lines)",
            status=TaskStatus.COMPLETED.value,
            assigned_agent_type="SECURITY",
            sequence_order=idx + 1,
            result=json.dumps({
                "findings_count": len(file_data.get("findings", [])),
                "language": file_data.get("language"),
                "lines": file_data.get("line_count"),
                "metrics": file_data.get("code_metrics", {}),
            }),
        )
        db.add(task)

    mission.total_tasks = len(analysis_files)
    mission.completed_tasks = len(analysis_files)

    # ── Step 4: Mark mission complete with a detailed final report ──────────
    if analysis_files:
        mission.status = MissionStatus.COMPLETED.value
        sev = analysis_report.get("severity_stats", {})
        top = analysis_report.get("all_findings", [])[:8]
        lines = [
            analysis_report.get("summary", "Analysis complete"),
            "",
            "TOP FINDINGS:",
        ]
        for f in top:
            lines.append(
                f"  [{f.get('severity', '?')}] {f.get('type', '?')} — "
                f"{f.get('line_content', '')[:70]} (line {f.get('line_number', '?')})"
            )
        if not top:
            lines.append("  ✅ No issues found across analyzed files.")
        if len(analysis_report.get("all_findings", [])) > 8:
            lines.append(f"  … and {analysis_report['total_findings'] - 8} more (see Analysis Report page)")
        mission.final_report = "\n".join(lines).replace("\x00", "")
    else:
        mission.status = MissionStatus.COMPLETED.value
        mission.final_report = "No files were uploaded to analyze. Upload files and create a new mission."

    await db.flush()

    await event_bus.publish(Event(
        EventTypes.MISSION_STARTED,
        {"mission_id": mission.mission_id, "analysis_files": len(analysis_files)},
        mission_id=mission.mission_id,
    ))
    return mission


async def complete_mission(db: AsyncSession, mission: Mission, report: str = None) -> Mission:
    mission.status = MissionStatus.COMPLETED.value
    mission.final_report = report
    await db.flush()

    await event_bus.publish(Event(
        EventTypes.MISSION_COMPLETED,
        {"mission_id": mission.mission_id},
        mission_id=mission.mission_id,
    ))
    return mission


async def cancel_mission(db: AsyncSession, mission: Mission) -> Mission:
    mission.status = MissionStatus.CANCELLED.value
    await db.flush()

    await event_bus.publish(Event(
        EventTypes.MISSION_CANCELLED,
        {"mission_id": mission.mission_id},
        mission_id=mission.mission_id,
    ))
    return mission


async def create_task(db: AsyncSession, mission: Mission, name: str,
                      description: str = None, agent_type: str = None,
                      sequence_order: int = 0) -> Task:
    task = Task(
        task_id=str(uuid4()),
        mission_id=mission.id,
        name=name,
        description=description,
        assigned_agent_type=agent_type,
        sequence_order=sequence_order,
    )
    db.add(task)
    mission.total_tasks = (mission.total_tasks or 0) + 1
    await db.flush()
    await db.refresh(task)

    await event_bus.publish(Event(
        EventTypes.TASK_CREATED,
        {"task_id": task.task_id, "name": name},
        mission_id=mission.mission_id, task_id=task.task_id,
    ))
    return task


async def list_tasks(db: AsyncSession, mission_id: str):
    mission = await get_mission(db, mission_id)
    if not mission:
        return []
    result = await db.execute(
        select(Task).where(Task.mission_id == mission.id).order_by(Task.sequence_order)
    )
    return result.scalars().all()


async def get_mission_analysis(db: AsyncSession, mission_id: str) -> dict | None:
    """Get the full analysis report for a mission."""
    mission = await get_mission(db, mission_id)
    if not mission:
        return None
    return mission.metadata_.get("analysis") if mission.metadata_ else None


async def register_agents(db: AsyncSession):
    """Seed default agents if not present."""
    result = await db.execute(select(Agent))
    if result.scalars().first():
        return

    agents = [
        Agent(agent_id=str(uuid4()), name="Planner Agent", type="PLANNER",
              description="Decomposes objectives into tasks and dependencies"),
        Agent(agent_id=str(uuid4()), name="Research Agent", type="RESEARCH",
              description="Retrieves documentation, context, and external knowledge"),
        Agent(agent_id=str(uuid4()), name="Code Agent", type="CODE",
              description="Analyzes code, proposes changes, generates patches and tests"),
        Agent(agent_id=str(uuid4()), name="Security Agent", type="SECURITY",
              description="Performs security analysis and produces prioritized findings"),
        Agent(agent_id=str(uuid4()), name="Testing Agent", type="TESTING",
              description="Generates and executes tests, analyzes failures"),
        Agent(agent_id=str(uuid4()), name="DevOps Agent", type="DEVOPS",
              description="Containerization, CI/CD, deployment preparation"),
        Agent(agent_id=str(uuid4()), name="Monitoring Agent", type="MONITORING",
              description="Health checks, metrics, logs, incident analysis"),
    ]
    db.add_all(agents)
    await db.flush()

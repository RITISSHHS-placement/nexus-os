"""Seed service — populates demo data on first run so the dashboard has life."""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mission import Mission
from app.models.task import Task
from app.models.misc import SecurityFinding, Deployment, Incident
from app.models.repository import Repository
from app.models.agent import Agent


def _uid() -> str:
    return str(uuid.uuid4())


def _days_ago(n: int) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=n)


async def seed_demo_data(db: AsyncSession) -> None:
    """Seed sample missions, security findings, deployments, incidents, and agent stats.
    Idempotent: only runs when the missions table is empty."""
    result = await db.execute(select(func.count()).select_from(Mission))
    if (result.scalar() or 0) > 0:
        return  # already seeded

    # ── Admin user ────────────────────────────────────────────────
    from app.models.user import User
    user_result = await db.execute(select(User).where(User.username == "admin"))
    admin = user_result.scalar_one_or_none()
    if not admin:
        return  # main.py seeds admin before this; bail if missing
    admin_id = admin.id

    # ── Sample repository ─────────────────────────────────────────
    repo = Repository(
        repository_id=_uid(),
        name="nexus-core",
        full_name="nexus-os/nexus-core",
        url="https://github.com/nexus-os/nexus-core",
        branch="main",
        description="Core services for the NEXUS platform",
        languages={"Python": 68, "TypeScript": 24, "Dockerfile": 8},
        indexed=True,
        last_indexed_at=_days_ago(1),
        connected_by_id=admin_id,
    )
    db.add(repo)
    await db.flush()

    # ── Sample missions ───────────────────────────────────────────
    mission_specs = [
        # (objective, status, risk, total, completed, failed, days_ago)
        ("Analyze payment-service auth flow for security vulnerabilities", "COMPLETED", "CRITICAL", 8, 8, 0, 14),
        ("Refactor user onboarding API and add integration tests", "COMPLETED", "MEDIUM", 6, 6, 0, 11),
        ("Audit infrastructure configs for compliance drift", "COMPLETED", "HIGH", 5, 5, 0, 9),
        ("Migrate legacy cron jobs to Kubernetes CronJobs", "COMPLETED", "HIGH", 7, 7, 0, 7),
        ("Generate API documentation from OpenAPI schemas", "COMPLETED", "LOW", 4, 4, 0, 5),
        ("Continuous security monitoring of production cluster", "RUNNING", "HIGH", 10, 6, 0, 2),
        ("Optimize slow PostgreSQL queries in reporting module", "RUNNING", "MEDIUM", 6, 2, 0, 1),
        ("Plan zero-downtime migration for billing database", "PLANNING", "CRITICAL", 9, 0, 0, 0),
        ("Fix flaky e2e tests in checkout pipeline", "FAILED", "MEDIUM", 5, 2, 2, 4),
        ("Draft disaster-recovery runbook for Q4", "DRAFT", "LOW", 3, 0, 0, 0),
    ]

    missions = []
    for objective, status, risk, total, completed, failed, days in mission_specs:
        m = Mission(
            mission_id=_uid(),
            objective=objective,
            status=status,
            risk_level=risk,
            created_by_id=admin_id,
            repository_id=repo.id,
            total_tasks=total,
            completed_tasks=completed,
            failed_tasks=failed,
            created_at=_days_ago(days + 2),
            updated_at=_days_ago(days),
        )
        db.add(m)
        missions.append(m)
    await db.flush()

    # ── Tasks for the first few missions ──────────────────────────
    task_templates = [
        ("UNDERSTAND", "RESEARCH", "Parse objective and gather context"),
        ("PLAN", "PLANNER", "Generate execution plan with task graph"),
        ("EXECUTE", "CODE", "Run analysis agents on target files"),
        ("VALIDATE", "TESTING", "Cross-check findings and deduplicate"),
        ("REPORT", "MONITORING", "Compile final report with recommendations"),
    ]
    for m in missions[:5]:
        for i, (phase, agent_type, title) in enumerate(task_templates[: max(m.total_tasks, 3)]):
            if i < m.completed_tasks:
                status = "COMPLETED"
            elif m.completed_tasks < m.total_tasks and i == m.completed_tasks:
                status = "RUNNING" if m.status == "RUNNING" else "PENDING"
            else:
                status = "PENDING"
            db.add(Task(
                task_id=_uid(),
                mission_id=m.id,
                name=title,
                description=f"Phase {phase} — {m.objective[:60]}",
                status=status,
                risk_level=m.risk_level,
                assigned_agent_type=agent_type,
                sequence_order=i,
            ))

    # ── Security findings ─────────────────────────────────────────
    findings = [
        ("CRITICAL", "SECRET", "config/settings.py", 42, "AWS Access Key hardcoded: AKIA...7F2Q", "Rotate the key immediately and move to a secrets vault", "secret-scanner"),
        ("CRITICAL", "VULNERABILITY", "api/auth.py", 118, "SQL Injection: string-formatted query built from user input", "Use parameterized queries via SQLAlchemy bound parameters", "sast-engine"),
        ("HIGH", "SECRET", "deploy/env.prod", 8, "Hardcoded database password in environment file", "Move credentials to environment variables or vault", "secret-scanner"),
        ("HIGH", "VULNERABILITY", "utils/exec.py", 56, "Command injection via subprocess with shell=True", "Use subprocess with argument lists and shell=False", "sast-engine"),
        ("HIGH", "VULNERABILITY", "web/render.py", 77, "XSS: user content rendered without escaping", "Escape output or use auto-escaping template engine", "sast-engine"),
        ("HIGH", "CONFIG", "k8s/deployment.yaml", 31, "Container running as root user", "Set runAsNonRoot: true and a non-privileged user", "k8s-audit"),
        ("MEDIUM", "VULNERABILITY", "crypto/hash.py", 12, "Weak hash algorithm MD5 used for tokens", "Switch to SHA-256 or bcrypt for token hashing", "sast-engine"),
        ("MEDIUM", "QUALITY", "services/report.py", 203, "Function exceeds 80 lines with nesting depth 5", "Extract helper functions and reduce nesting", "quality-check"),
        ("MEDIUM", "CONFIG", "docker/Dockerfile", 19, "Debug mode enabled in production image", "Disable DEBUG flag in production builds", "config-audit"),
        ("MEDIUM", "SECRET", "tests/fixtures.py", 15, "Stripe test API key committed to repository", "Remove key and add fixtures dir to .gitignore", "secret-scanner"),
        ("LOW", "QUALITY", "api/routes.py", 88, " TODO: refactor rate limiter before launch", "Track and resolve TODO before release", "quality-check"),
        ("LOW", "CONFIG", "app/settings.py", 27, "Verbose logging enabled in production", "Set log level to INFO for production", "config-audit"),
    ]
    for sev, cat, path, line, evidence, rec, scanner in findings:
        db.add(SecurityFinding(
            finding_id=_uid(),
            repository_id=repo.id,
            severity=sev,
            category=cat,
            confidence="HIGH",
            file_path=path,
            line_number=line,
            evidence=evidence,
            recommendation=rec,
            status="OPEN",
            scanner=scanner,
            created_at=_days_ago(3),
        ))

    # ── Deployments ───────────────────────────────────────────────
    db.add(Deployment(
        deployment_id=_uid(), mission_id=missions[3].id, repository_id=repo.id,
        status="SUCCESS", environment="staging", image_tag="nexus-core:1.4.2",
        namespace="nexus-staging", health_check_url="https://staging.nexus-os.local/health",
        rollback_available=True, logs="Build OK · Push OK · Rollout OK · Health check passed",
        created_at=_days_ago(6),
    ))
    db.add(Deployment(
        deployment_id=_uid(), mission_id=missions[0].id, repository_id=repo.id,
        status="SUCCESS", environment="sandbox", image_tag="nexus-core:1.4.0",
        namespace="nexus-sandbox", rollback_available=True,
        logs="Build OK · Rollout OK", created_at=_days_ago(12),
    ))
    db.add(Deployment(
        deployment_id=_uid(), mission_id=missions[2].id, repository_id=repo.id,
        status="FAILED", environment="production", image_tag="nexus-core:1.4.1",
        namespace="nexus-prod", rollback_available=True,
        logs="Build OK · Rollout FAILED: readiness probe timeout after 120s",
        created_at=_days_ago(8),
    ))

    # ── Incidents ─────────────────────────────────────────────────
    db.add(Incident(
        incident_id=_uid(), mission_id=missions[8].id,
        severity="HIGH", status="MITIGATING",
        title="Checkout pipeline e2e suite failing intermittently",
        description="3 of 5 e2e tests fail non-deterministically on the checkout flow, blocking deployments.",
        root_cause_analysis="Race condition: test assertions run before async payment webhook completes. Timing depends on external sandbox latency.",
        remediation="Replace sleep-based waits with event-driven waits on webhook receipt; add retry with backoff on assertion step.",
        detected_at=_days_ago(4),
    ))
    db.add(Incident(
        incident_id=_uid(), mission_id=missions[2].id,
        severity="MEDIUM", status="RESOLVED",
        title="Production rollout failed readiness probe",
        description="nexus-core:1.4.1 rollout to production timed out on readiness probe.",
        root_cause_analysis="New version depends on a config key missing in the production ConfigMap, causing startup crash loop.",
        remediation="Added missing CONFIG key to ConfigMap and redeployed. Rollback was available but not needed after fix.",
        detected_at=_days_ago(8), resolved_at=_days_ago(8) + timedelta(hours=2),
    ))

    # ── Agent stats ───────────────────────────────────────────────
    agent_stats = {
        "PLANNER": (34, 33, 1, 820.0),
        "RESEARCH": (41, 40, 1, 1240.0),
        "CODE": (52, 48, 4, 2100.0),
        "SECURITY": (38, 37, 1, 1650.0),
        "TESTING": (29, 27, 2, 1900.0),
        "DEVOPS": (22, 21, 1, 2450.0),
        "MONITORING": (45, 45, 0, 640.0),
    }
    result = await db.execute(select(Agent))
    for agent in result.scalars().all():
        total, ok, failed, avg_ms = agent_stats.get(agent.type, (0, 0, 0, 0.0))
        agent.total_runs = total
        agent.successful_runs = ok
        agent.failed_runs = failed
        agent.avg_execution_time_ms = avg_ms

    await db.commit()

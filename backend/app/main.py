"""NEXUS OS — Autonomous AI Engineering & Cloud Operations Platform."""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import engine, async_session, Base
from app.core.events import event_bus
from app.services.mission import register_agents
from app.realtime import setup_event_forwarding

# Import all models to ensure they are registered
from app.models import *  # noqa

from app.api import auth, missions, agents, repositories, security, websocket

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    # Create tables (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed agents
    async with async_session() as db:
        await register_agents(db)
        await db.commit()

    # Seed default admin user
    from sqlalchemy import select
    from app.models.user import User
    from app.core.security import hash_password
    async with async_session() as db:
        result = await db.execute(select(User).where(User.username == "admin"))
        if not result.scalar_one_or_none():
            admin = User(
                email="admin@nexus-os.local",
                username="admin",
                password_hash=hash_password("admin123"),
                display_name="Admin",
                role="ADMIN",
            )
            db.add(admin)
            await db.commit()

    # Seed demo data (missions, findings, deployments, incidents, agent stats)
    from app.services.seed import seed_demo_data
    async with async_session() as db:
        await seed_demo_data(db)

    # Setup WebSocket event forwarding
    await setup_event_forwarding()

    yield

    # Cleanup
    await engine.dispose()


app = FastAPI(
    title="NEXUS OS API",
    description="Autonomous AI Engineering & Cloud Operations Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers
app.include_router(auth.router)
app.include_router(missions.router)
app.include_router(agents.router)
app.include_router(repositories.router)
app.include_router(security.router)
app.include_router(websocket.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "nexus-os-api", "version": "1.0.0"}


@app.get("/api/dashboard/stats")
async def dashboard_stats():
    """Aggregate dashboard statistics."""
    from app.observability import metrics_collector
    summary = metrics_collector.get_summary()
    from app.mcp.router import tool_router
    from app.realtime import ws_manager
    return {
        **summary,
        "registered_tools": len(tool_router.list_tools()),
        "active_websocket_connections": len(ws_manager._global_connections),
    }

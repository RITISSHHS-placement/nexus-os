"""In-process event bus (Redis-backed in production)."""
import asyncio
import json
from datetime import datetime, timezone
from typing import Any, Callable
from uuid import uuid4

from collections import defaultdict


class Event:
    def __init__(self, event_type: str, data: dict, mission_id: str = None,
                 task_id: str = None, agent_id: str = None):
        self.event_id = str(uuid4())
        self.event_type = event_type
        self.data = data
        self.mission_id = mission_id
        self.task_id = task_id
        self.agent_id = agent_id
        self.correlation_id = str(uuid4())
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.schema_version = "1.0"

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "data": self.data,
            "mission_id": self.mission_id,
            "task_id": self.task_id,
            "agent_id": self.agent_id,
            "correlation_id": self.correlation_id,
            "timestamp": self.timestamp,
            "schema_version": self.schema_version,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())


class EventBus:
    """Simple in-process event bus. Swap to Redis/Kafka in production."""

    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._subscribers: list[Callable] = []

    def subscribe(self, event_type: str, handler: Callable):
        self._handlers[event_type].append(handler)

    def subscribe_all(self, handler: Callable):
        self._subscribers.append(handler)

    async def publish(self, event: Event):
        for handler in self._handlers.get(event.event_type, []):
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                print(f"Event handler error for {event.event_type}: {e}")

        for handler in self._subscribers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                print(f"Event subscriber error: {e}")


# Global event bus instance
event_bus = EventBus()


# Event type constants
class EventTypes:
    MISSION_CREATED = "mission.created"
    MISSION_PLANNED = "mission.planned"
    MISSION_STARTED = "mission.started"
    MISSION_COMPLETED = "mission.completed"
    MISSION_FAILED = "mission.failed"
    MISSION_CANCELLED = "mission.cancelled"

    TASK_CREATED = "task.created"
    TASK_STARTED = "task.started"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"

    AGENT_STARTED = "agent.started"
    AGENT_COMPLETED = "agent.completed"
    AGENT_FAILED = "agent.failed"

    TOOL_CALLED = "tool.called"
    TOOL_COMPLETED = "tool.completed"
    TOOL_FAILED = "tool.failed"

    APPROVAL_REQUESTED = "approval.requested"
    APPROVAL_GRANTED = "approval.granted"
    APPROVAL_DENIED = "approval.denied"

    DEPLOYMENT_STARTED = "deployment.started"
    DEPLOYMENT_COMPLETED = "deployment.completed"
    DEPLOYMENT_FAILED = "deployment.failed"

    INCIDENT_DETECTED = "incident.detected"
    INCIDENT_RESOLVED = "incident.resolved"

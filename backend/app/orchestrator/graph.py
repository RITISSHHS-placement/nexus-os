"""Orchestrator graph — the main mission execution pipeline."""
import asyncio
from typing import Any
from uuid import uuid4

from app.orchestrator.state import MissionPhase
from app.orchestrator.planner import create_default_plan
from app.core.events import event_bus, Event, EventTypes


class OrchestratorState:
    """Holds all state for a single mission execution."""

    def __init__(self, mission_id: str, objective: str, user_id: int):
        self.mission_id = mission_id
        self.objective = objective
        self.user_id = user_id
        self.phase = MissionPhase.UNDERSTAND
        self.plan = None
        self.tasks = []
        self.agent_results = {}
        self.context = {}
        self.approvals_needed = []
        self.retries = 0
        self.max_retries = 3
        self.error = None
        self.artifacts = []
        self.audit_trail = []

    def log(self, message: str):
        self.audit_trail.append({"phase": self.phase.value, "message": message})


async def run_orchestrator(mission_id: str, objective: str, user_id: int):
    """
    Main orchestration loop. In production this would be a LangGraph StateGraph.
    For now, it's a deterministic pipeline that demonstrates the full lifecycle.
    """
    state = OrchestratorState(mission_id, objective, user_id)

    try:
        # Phase 1: UNDERSTAND
        state.log("Analyzing objective")
        state.phase = MissionPhase.UNDERSTAND
        await event_bus.publish(Event(
            EventTypes.MISSION_PLANNED,
            {"mission_id": mission_id, "phase": "UNDERSTAND"},
            mission_id=mission_id,
        ))

        # Phase 2: PLAN
        state.phase = MissionPhase.PLAN
        plan = create_default_plan(objective)
        state.plan = plan
        state.tasks = plan.tasks
        state.log(f"Created plan with {len(plan.tasks)} tasks")

        await event_bus.publish(Event(
            EventTypes.MISSION_PLANNED,
            {"mission_id": mission_id, "phase": "PLAN", "tasks": len(plan.tasks)},
            mission_id=mission_id,
        ))

        # Phase 3: DELEGATE + RETRIEVE_CONTEXT + EXECUTE
        state.phase = MissionPhase.DELEGATE
        for task_def in plan.tasks:
            agent_type = task_def["agent_type"]
            state.log(f"Delegating '{task_def['name']}' to {agent_type} agent")

            # Retrieve context
            state.phase = MissionPhase.RETRIEVE_CONTEXT
            state.context[task_def["name"]] = {"source": "repository", "objective": objective}

            # Execute
            state.phase = MissionPhase.EXECUTE
            result = await execute_agent_task(agent_type, task_def, state)
            state.agent_results[task_def["name"]] = result

            # Validate
            state.phase = MissionPhase.VALIDATE
            if result.get("status") == "SUCCESS":
                state.log(f"Task '{task_def['name']}' validated successfully")
            else:
                state.log(f"Task '{task_def['name']}' validation failed: {result.get('error')}")
                if state.retries < state.max_retries:
                    state.retries += 1
                    state.phase = MissionPhase.REPLAN
                    state.phase = MissionPhase.EXECUTE
                else:
                    state.log(f"Max retries reached for '{task_def['name']}'")

        # Phase: COMPLETE
        state.phase = MissionPhase.COMPLETE
        state.log("Mission completed successfully")

        await event_bus.publish(Event(
            EventTypes.MISSION_COMPLETED,
            {"mission_id": mission_id, "results": state.agent_results},
            mission_id=mission_id,
        ))

        return {
            "status": "COMPLETED",
            "tasks": state.tasks,
            "results": state.agent_results,
            "audit_trail": state.audit_trail,
        }

    except Exception as e:
        state.phase = MissionPhase.FAIL
        state.error = str(e)
        state.log(f"Mission failed: {e}")

        await event_bus.publish(Event(
            EventTypes.MISSION_FAILED,
            {"mission_id": mission_id, "error": str(e)},
            mission_id=mission_id,
        ))

        return {"status": "FAILED", "error": str(e), "audit_trail": state.audit_trail}


async def execute_agent_task(agent_type: str, task_def: dict, state: OrchestratorState) -> dict:
    """Simulate agent execution. In production, calls LLM + tools."""
    await event_bus.publish(Event(
        EventTypes.AGENT_STARTED,
        {"agent_type": agent_type, "task": task_def["name"]},
        mission_id=state.mission_id, agent_id=agent_type,
    ))

    # In production, this is where LLM + tool calls happen
    result = {
        "status": "SUCCESS",
        "summary": f"{agent_type} agent completed: {task_def['name']}",
        "evidence": [],
        "artifacts": [],
        "tool_calls": [],
        "validation": {"passed": True},
        "risks": [],
        "next_steps": [],
    }

    await event_bus.publish(Event(
        EventTypes.AGENT_COMPLETED,
        {"agent_type": agent_type, "task": task_def["name"], "result": "SUCCESS"},
        mission_id=state.mission_id, agent_id=agent_type,
    ))

    return result

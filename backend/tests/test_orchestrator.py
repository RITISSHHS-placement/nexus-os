"""Orchestrator tests."""
import pytest
from app.orchestrator.state import MissionPhase, can_transition, TRANSITIONS
from app.orchestrator.planner import create_default_plan


def test_valid_transitions():
    assert can_transition(MissionPhase.UNDERSTAND, MissionPhase.PLAN)
    assert can_transition(MissionPhase.PLAN, MissionPhase.DELEGATE)
    assert can_transition(MissionPhase.DELEGATE, MissionPhase.RETRIEVE_CONTEXT)
    assert can_transition(MissionPhase.RETRIEVE_CONTEXT, MissionPhase.EXECUTE)
    assert can_transition(MissionPhase.EXECUTE, MissionPhase.VALIDATE)
    assert can_transition(MissionPhase.VALIDATE, MissionPhase.COMPLETE)


def test_invalid_transitions():
    assert not can_transition(MissionPhase.UNDERSTAND, MissionPhase.COMPLETE)
    assert not can_transition(MissionPhase.COMPLETE, MissionPhase.PLAN)
    assert not can_transition(MissionPhase.FAIL, MissionPhase.PLAN)


def test_plan_generation_deploy():
    plan = create_default_plan("Analyze the repo and prepare for production deployment")
    names = [t["name"] for t in plan.tasks]
    assert "Analyze Repository Architecture" in names
    assert "Security Analysis" in names
    assert "Containerization & Deployment" in names
    assert len(plan.tasks) >= 3


def test_plan_generation_security():
    plan = create_default_plan("Run security audit on the codebase")
    names = [t["name"] for t in plan.tasks]
    assert "Security Analysis" in names
    assert "Analyze Repository Architecture" in names


def test_plan_generation_generic():
    plan = create_default_plan("Do something amazing")
    assert len(plan.tasks) >= 2  # At least architecture + code review

"""Mission state machine — manages lifecycle transitions."""
from enum import Enum


class MissionPhase(str, Enum):
    UNDERSTAND = "UNDERSTAND"
    PLAN = "PLAN"
    DELEGATE = "DELEGATE"
    RETRIEVE_CONTEXT = "RETRIEVE_CONTEXT"
    EXECUTE = "EXECUTE"
    VALIDATE = "VALIDATE"
    APPROVE = "APPROVE"
    COMPLETE = "COMPLETE"
    REPLAN = "REPLAN"
    ESCALATE = "ESCALATE"
    FAIL = "FAIL"


# Valid transitions: from_state -> set of allowed to_states
TRANSITIONS = {
    MissionPhase.UNDERSTAND: {MissionPhase.PLAN, MissionPhase.FAIL},
    MissionPhase.PLAN: {MissionPhase.DELEGATE, MissionPhase.FAIL, MissionPhase.REPLAN},
    MissionPhase.DELEGATE: {MissionPhase.RETRIEVE_CONTEXT, MissionPhase.EXECUTE, MissionPhase.FAIL},
    MissionPhase.RETRIEVE_CONTEXT: {MissionPhase.EXECUTE, MissionPhase.FAIL},
    MissionPhase.EXECUTE: {MissionPhase.VALIDATE, MissionPhase.APPROVE, MissionPhase.FAIL, MissionPhase.REPLAN},
    MissionPhase.VALIDATE: {MissionPhase.COMPLETE, MissionPhase.REPLAN, MissionPhase.ESCALATE, MissionPhase.FAIL},
    MissionPhase.APPROVE: {MissionPhase.EXECUTE, MissionPhase.ESCALATE, MissionPhase.FAIL},
    MissionPhase.REPLAN: {MissionPhase.PLAN, MissionPhase.FAIL},
    MissionPhase.ESCALATE: {MissionPhase.FAIL},
    MissionPhase.COMPLETE: set(),
    MissionPhase.FAIL: set(),
}


def can_transition(current: MissionPhase, target: MissionPhase) -> bool:
    return target in TRANSITIONS.get(current, set())

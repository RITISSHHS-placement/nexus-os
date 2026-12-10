"""Planner node — decomposes a mission objective into a structured task graph."""
from typing import Any


class PlanResult:
    def __init__(self, tasks: list[dict], metadata: dict = None):
        self.tasks = tasks
        self.metadata = metadata or {}


def create_default_plan(objective: str) -> PlanResult:
    """
    Create a structured plan from an objective.
    In production, this calls an LLM with structured output.
    For now, returns a template-based plan that works for common workflows.
    """
    objective_lower = objective.lower()
    tasks = []

    # Always start with analysis
    tasks.append({
        "name": "Analyze Repository Architecture",
        "description": "Understand the project structure, tech stack, and architecture",
        "agent_type": "RESEARCH",
        "risk_level": "LOW",
        "sequence": 0,
    })

    # Security analysis
    if any(w in objective_lower for w in ["security", "vulnerability", "audit", "scan"]):
        tasks.append({
            "name": "Security Analysis",
            "description": "Run SAST, dependency scanning, and secrets detection",
            "agent_type": "SECURITY",
            "risk_level": "LOW",
            "sequence": 1,
        })

    # Code analysis
    if any(w in objective_lower for w in ["code", "refactor", "fix", "improve", "analyze"]):
        tasks.append({
            "name": "Code Analysis & Improvements",
            "description": "Analyze code quality and generate improvement suggestions",
            "agent_type": "CODE",
            "risk_level": "MEDIUM",
            "sequence": 2,
        })

    # Testing
    if any(w in objective_lower for w in ["test", "coverage", "quality"]):
        tasks.append({
            "name": "Generate & Run Tests",
            "description": "Create comprehensive test suite and run validation",
            "agent_type": "TESTING",
            "risk_level": "LOW",
            "sequence": 3,
        })

    # DevOps / deployment
    if any(w in objective_lower for w in ["deploy", "docker", "kubernetes", "k8s",
                                           "production", "container", "helm"]):
        tasks.append({
            "name": "Containerization & Deployment",
            "description": "Create Dockerfile, K8s manifests, and deployment config",
            "agent_type": "DEVOPS",
            "risk_level": "HIGH",
            "sequence": 4,
        })

    # Monitoring setup
    if any(w in objective_lower for w in ["monitor", "observ", "metric", "health"]):
        tasks.append({
            "name": "Set Up Monitoring & Observability",
            "description": "Configure health checks, metrics, and alerting",
            "agent_type": "MONITORING",
            "risk_level": "LOW",
            "sequence": 5,
        })

    # If no specific tasks matched, add generic ones
    if len(tasks) == 1:
        tasks.append({
            "name": "Code Review & Recommendations",
            "description": "Review code and provide actionable recommendations",
            "agent_type": "CODE",
            "risk_level": "MEDIUM",
            "sequence": 1,
        })
        tasks.append({
            "name": "Generate Summary Report",
            "description": "Compile findings and generate a final report",
            "agent_type": "PLANNER",
            "risk_level": "LOW",
            "sequence": 2,
        })

    return PlanResult(tasks=tasks, metadata={"objective": objective, "task_count": len(tasks)})

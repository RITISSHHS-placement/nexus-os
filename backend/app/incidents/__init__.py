"""Incident Detection and Root Cause Analysis."""
from uuid import uuid4
from datetime import datetime, timezone
from typing import Any


# Detection rules
DETECTION_RULES = [
    {
        "name": "high_error_rate",
        "description": "Mission failure rate exceeds threshold",
        "severity": "HIGH",
        "condition": lambda metrics: metrics.get("failure_rate", 0) > 0.5,
    },
    {
        "name": "slow_response",
        "description": "Mission execution time exceeds threshold",
        "severity": "MEDIUM",
        "condition": lambda metrics: metrics.get("duration_seconds", 0) > 300,
    },
    {
        "name": "tool_failure_cascade",
        "description": "Multiple consecutive tool failures",
        "severity": "HIGH",
        "condition": lambda metrics: metrics.get("consecutive_tool_failures", 0) >= 3,
    },
    {
        "name": "resource_exhaustion",
        "description": "Token usage approaching limits",
        "severity": "MEDIUM",
        "condition": lambda metrics: metrics.get("tokens_used", 0) > 100000,
    },
    {
        "name": "approval_backlog",
        "description": "Too many pending approvals",
        "severity": "LOW",
        "condition": lambda metrics: metrics.get("pending_approvals", 0) > 5,
    },
    {
        "name": "deployment_health_failure",
        "description": "Deployment health check failing",
        "severity": "CRITICAL",
        "condition": lambda metrics: metrics.get("health_check_failures", 0) >= 3,
    },
]


class IncidentDetector:
    """Detects incidents from metrics and events."""

    def __init__(self):
        self._active_incidents: list[dict] = []

    def check(self, metrics: dict) -> list[dict]:
        """Run all detection rules against current metrics."""
        new_incidents = []
        for rule in DETECTION_RULES:
            try:
                if rule["condition"](metrics):
                    incident = {
                        "incident_id": str(uuid4()),
                        "rule": rule["name"],
                        "severity": rule["severity"],
                        "title": rule["description"],
                        "description": f"Rule '{rule['name']}' triggered",
                        "detected_at": datetime.now(timezone.utc).isoformat(),
                        "status": "DETECTED",
                        "metrics_snapshot": metrics,
                    }
                    self._active_incidents.append(incident)
                    new_incidents.append(incident)
            except Exception:
                continue
        return new_incidents

    def get_active_incidents(self) -> list[dict]:
        return [i for i in self._active_incidents if i["status"] != "RESOLVED"]

    def resolve_incident(self, incident_id: str, resolution: str = None):
        for incident in self._active_incidents:
            if incident["incident_id"] == incident_id:
                incident["status"] = "RESOLVED"
                incident["resolution"] = resolution
                incident["resolved_at"] = datetime.now(timezone.utc).isoformat()
                return True
        return False


class RCALite:
    """Lightweight Root Cause Analysis engine."""

    @staticmethod
    def analyze(incident: dict, context: dict = None) -> dict:
        """Perform basic root cause analysis."""
        context = context or {}
        root_cause = "Unknown"
        recommendations = []

        rule = incident.get("rule", "")

        if rule == "high_error_rate":
            root_cause = "High failure rate indicates systemic issues in agent execution or tool access"
            recommendations = [
                "Check agent connectivity and LLM API status",
                "Verify tool permissions and authorization",
                "Review recent configuration changes",
                "Check database connectivity",
            ]
        elif rule == "slow_response":
            root_cause = "Mission execution exceeding time thresholds"
            recommendations = [
                "Check LLM API latency",
                "Review tool execution timeouts",
                "Consider task decomposition",
            ]
        elif rule == "tool_failure_cascade":
            root_cause = "Multiple tool failures suggest infrastructure or permission issues"
            recommendations = [
                "Check MCP server health",
                "Verify API tokens and credentials",
                "Review rate limiting",
            ]
        elif rule == "deployment_health_failure":
            root_cause = "Deployment health checks failing consistently"
            recommendations = [
                "Check container logs for errors",
                "Verify resource limits and requests",
                "Review deployment configuration",
                "Check network policies",
            ]

        return {
            "incident_id": incident.get("incident_id"),
            "root_cause": root_cause,
            "recommendations": recommendations,
            "context_used": list(context.keys()),
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
        }


# Global instances
incident_detector = IncidentDetector()
rca_engine = RCALite()

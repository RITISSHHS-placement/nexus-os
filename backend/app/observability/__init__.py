"""Observability — Metrics collection and tracking."""
from datetime import datetime, timezone
from dataclasses import dataclass, field


@dataclass
class MissionMetrics:
    """Track metrics for a single mission."""
    mission_id: str
    tasks_total: int = 0
    tasks_completed: int = 0
    tasks_failed: int = 0
    agents_used: list[str] = field(default_factory=list)
    tool_calls_total: int = 0
    tool_calls_success: int = 0
    tool_calls_failed: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    start_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    end_time: datetime = None

    @property
    def duration_seconds(self) -> float:
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return (datetime.now(timezone.utc) - self.start_time).total_seconds()

    @property
    def success_rate(self) -> float:
        if self.tasks_total == 0:
            return 0.0
        return self.tasks_completed / self.tasks_total

    def to_dict(self) -> dict:
        return {
            "mission_id": self.mission_id,
            "tasks_total": self.tasks_total,
            "tasks_completed": self.tasks_completed,
            "tasks_failed": self.tasks_failed,
            "success_rate": round(self.success_rate, 2),
            "duration_seconds": round(self.duration_seconds, 2),
            "agents_used": self.agents_used,
            "tool_calls_total": self.tool_calls_total,
            "tool_calls_success": self.tool_calls_success,
            "tool_calls_failed": self.tool_calls_failed,
            "total_tokens": self.total_tokens,
            "estimated_cost_usd": round(self.estimated_cost_usd, 4),
        }


class MetricsCollector:
    """Collects and aggregates mission-level metrics."""

    def __init__(self):
        self._missions: dict[str, MissionMetrics] = {}

    def start_mission(self, mission_id: str) -> MissionMetrics:
        metrics = MissionMetrics(mission_id=mission_id)
        self._missions[mission_id] = metrics
        return metrics

    def get_mission_metrics(self, mission_id: str) -> MissionMetrics | None:
        return self._missions.get(mission_id)

    def end_mission(self, mission_id: str):
        if mission_id in self._missions:
            self._missions[mission_id].end_time = datetime.now(timezone.utc)

    def get_all_metrics(self) -> dict:
        return {mid: m.to_dict() for mid, m in self._missions.items()}

    def get_summary(self) -> dict:
        missions = list(self._missions.values())
        if not missions:
            return {"total_missions": 0}
        return {
            "total_missions": len(missions),
            "avg_success_rate": sum(m.success_rate for m in missions) / len(missions),
            "avg_duration_seconds": sum(m.duration_seconds for m in missions) / len(missions),
            "total_tool_calls": sum(m.tool_calls_total for m in missions),
            "total_tokens": sum(m.total_tokens for m in missions),
        }


# Global metrics collector
metrics_collector = MetricsCollector()

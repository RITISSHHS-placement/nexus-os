"""Incident Detection tests."""
import pytest
from app.incidents import IncidentDetector, RCALite


def test_detect_high_error_rate():
    detector = IncidentDetector()
    incidents = detector.check({"failure_rate": 0.8})
    assert len(incidents) >= 1
    assert incidents[0]["severity"] == "HIGH"


def test_detect_slow_response():
    detector = IncidentDetector()
    incidents = detector.check({"duration_seconds": 500})
    assert len(incidents) >= 1
    assert incidents[0]["rule"] == "slow_response"


def test_no_incident_normal_metrics():
    detector = IncidentDetector()
    incidents = detector.check({
        "failure_rate": 0.1,
        "duration_seconds": 30,
        "consecutive_tool_failures": 0,
        "tokens_used": 5000,
        "pending_approvals": 1,
        "health_check_failures": 0,
    })
    assert len(incidents) == 0


def test_rca_analysis():
    rca = RCALite()
    incident = {"incident_id": "test-123", "rule": "high_error_rate"}
    result = rca.analyze(incident)
    assert result["root_cause"] != "Unknown"
    assert len(result["recommendations"]) > 0


def test_resolve_incident():
    detector = IncidentDetector()
    incidents = detector.check({"failure_rate": 0.8})
    assert len(incidents) >= 1
    iid = incidents[0]["incident_id"]
    assert detector.resolve_incident(iid, "Fixed root cause")
    assert len(detector.get_active_incidents()) == 0

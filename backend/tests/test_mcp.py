"""MCP Tool Router tests."""
import asyncio
import pytest
from app.mcp.router import tool_router, ToolDefinition


def test_tools_registered():
    tools = tool_router.list_tools()
    assert len(tools) >= 8
    tool_names = [t.name for t in tools]
    assert "github.read_repo" in tool_names
    assert "docker.build" in tool_names


def test_low_risk_no_approval():
    assert not tool_router.requires_approval("github.read_repo")
    assert not tool_router.requires_approval("pg.inspect_schema")


def test_high_risk_requires_approval():
    assert tool_router.requires_approval("github.create_pr")
    assert tool_router.requires_approval("k8s.deploy")


def test_risk_classification():
    assert tool_router.classify_risk("github.read_repo", {}) == "LOW"
    assert tool_router.classify_risk("github.create_branch", {}) == "MEDIUM"
    assert tool_router.classify_risk("github.create_pr", {}) == "HIGH"
    assert tool_router.classify_risk("unknown_tool", {}) == "CRITICAL"

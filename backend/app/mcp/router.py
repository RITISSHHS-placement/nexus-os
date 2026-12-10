"""Tool Router — controls all external tool access with authorization and audit."""
from datetime import datetime, timezone
from uuid import uuid4
from typing import Any, Callable

from app.core.events import event_bus, Event, EventTypes


class ToolDefinition:
    def __init__(self, name: str, description: str, risk_level: str,
                 parameters_schema: dict = None, requires_approval: bool = False):
        self.name = name
        self.description = description
        self.risk_level = risk_level  # LOW, MEDIUM, HIGH, CRITICAL
        self.parameters_schema = parameters_schema or {}
        self.requires_approval = requires_approval


class ToolRouter:
    """Central tool router with authorization and audit."""

    def __init__(self):
        self._tools: dict[str, ToolDefinition] = {}
        self._handlers: dict[str, Callable] = {}

    def register_tool(self, tool: ToolDefinition, handler: Callable):
        self._tools[tool.name] = tool
        self._handlers[tool.name] = handler

    def get_tool(self, name: str) -> ToolDefinition | None:
        return self._tools.get(name)

    def list_tools(self) -> list[ToolDefinition]:
        return list(self._tools.values())

    def requires_approval(self, tool_name: str) -> bool:
        tool = self._tools.get(tool_name)
        if not tool:
            return True
        return tool.requires_approval or tool.risk_level in ("HIGH", "CRITICAL")

    def classify_risk(self, tool_name: str, parameters: dict) -> str:
        tool = self._tools.get(tool_name)
        if not tool:
            return "CRITICAL"
        return tool.risk_level

    async def execute(self, tool_name: str, parameters: dict,
                      context: dict = None) -> dict:
        """Execute a tool call with full audit trail."""
        tool_call_id = str(uuid4())
        context = context or {}

        tool = self._tools.get(tool_name)
        if not tool:
            return {"success": False, "error": f"Unknown tool: {tool_name}",
                    "tool_call_id": tool_call_id}

        # Check authorization
        if self.requires_approval(tool_name):
            return {
                "success": False,
                "error": f"Tool '{tool_name}' requires approval (risk: {tool.risk_level})",
                "tool_call_id": tool_call_id,
                "requires_approval": True,
            }

        # Publish tool call event
        await event_bus.publish(Event(
            EventTypes.TOOL_CALLED,
            {"tool_name": tool_name, "parameters": parameters},
            tool_call_id=tool_call_id,
        ))

        start_time = datetime.now(timezone.utc)
        try:
            handler = self._handlers.get(tool_name)
            result = await handler(parameters, context) if handler else {}
            elapsed = int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)

            await event_bus.publish(Event(
                EventTypes.TOOL_COMPLETED,
                {"tool_name": tool_name, "success": True},
                tool_call_id=tool_call_id,
            ))

            return {
                "success": True,
                "result": result,
                "tool_call_id": tool_call_id,
                "execution_time_ms": elapsed,
            }

        except Exception as e:
            await event_bus.publish(Event(
                EventTypes.TOOL_FAILED,
                {"tool_name": tool_name, "error": str(e)},
                tool_call_id=tool_call_id,
            ))
            return {"success": False, "error": str(e), "tool_call_id": tool_call_id}


# Global tool router instance
tool_router = ToolRouter()


# Register built-in tools
def _register_default_tools():
    """Register the initial MCP tools."""

    async def github_read_repo(params, context):
        return {"files": ["README.md", "src/main.py"], "languages": {"Python": 85}}

    async def github_create_branch(params, context):
        return {"branch": params.get("branch_name", "feature/nexus"), "created": True}

    async def github_create_pr(params, context):
        return {"pr_number": 42, "url": f"https://github.com/example/pull/42"}

    async def docker_build(params, context):
        return {"image": "nexus-app:latest", "size_mb": 120}

    async def k8s_deploy(params, context):
        return {"namespace": "sandbox", "replicas": 3, "status": "ready"}

    async def pg_inspect_schema(params, context):
        return {"tables": ["users", "missions", "tasks", "agents"], "columns": {}}

    async def security_sast(params, context):
        return {"findings_count": 5, "critical": 0, "high": 1}

    async def monitoring_health(params, context):
        return {"status": "healthy", "uptime": 99.9}

    tools = [
        ToolDefinition("github.read_repo", "Read repository structure", "LOW",
                        {"repo_url": {"type": "string"}}),
        ToolDefinition("github.create_branch", "Create a git branch", "MEDIUM",
                        {"branch_name": {"type": "string"}}, True),
        ToolDefinition("github.create_pr", "Create a pull request", "HIGH",
                        {"title": {"type": "string"}, "body": {"type": "string"}}, True),
        ToolDefinition("docker.build", "Build a Docker image", "MEDIUM",
                        {"dockerfile": {"type": "string"}}),
        ToolDefinition("k8s.deploy", "Deploy to Kubernetes", "HIGH",
                        {"namespace": {"type": "string"}}, True),
        ToolDefinition("pg.inspect_schema", "Inspect database schema", "LOW"),
        ToolDefinition("security.sast", "Run SAST scan", "LOW"),
        ToolDefinition("monitoring.health", "Check health status", "LOW"),
    ]

    handlers = [github_read_repo, github_create_branch, github_create_pr,
                docker_build, k8s_deploy, pg_inspect_schema, security_sast,
                monitoring_health]

    for tool, handler in zip(tools, handlers):
        tool_router.register_tool(tool, handler)


_register_default_tools()

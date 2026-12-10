"""Real-time WebSocket event system."""
import json
import asyncio
from typing import Set
from fastapi import WebSocket

from app.core.events import event_bus, Event


class ConnectionManager:
    """Manages WebSocket connections for live mission updates."""

    def __init__(self):
        self._connections: dict[str, Set[WebSocket]] = {}
        self._global_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket, mission_id: str = None):
        await websocket.accept()
        self._global_connections.add(websocket)
        if mission_id:
            if mission_id not in self._connections:
                self._connections[mission_id] = set()
            self._connections[mission_id].add(websocket)

    def disconnect(self, websocket: WebSocket, mission_id: str = None):
        self._global_connections.discard(websocket)
        if mission_id and mission_id in self._connections:
            self._connections[mission_id].discard(websocket)
            if not self._connections[mission_id]:
                del self._connections[mission_id]

    async def send_to_mission(self, mission_id: str, message: dict):
        if mission_id in self._connections:
            dead = set()
            for ws in self._connections[mission_id]:
                try:
                    await ws.send_json(message)
                except Exception:
                    dead.add(ws)
            for ws in dead:
                self._connections[mission_id].discard(ws)

    async def broadcast(self, message: dict):
        dead = set()
        for ws in self._global_connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self._global_connections.discard(ws)


# Global connection manager
ws_manager = ConnectionManager()


async def setup_event_forwarding():
    """Forward events to WebSocket connections."""
    async def _forward(event: Event):
        message = event.to_dict()
        # Send to mission-specific subscribers
        if event.mission_id:
            await ws_manager.send_to_mission(event.mission_id, message)
        # Also broadcast globally
        await ws_manager.broadcast(message)

    event_bus.subscribe_all(_forward)

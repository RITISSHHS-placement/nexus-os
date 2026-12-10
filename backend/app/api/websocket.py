"""WebSocket endpoint for live mission updates."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.realtime import ws_manager

router = APIRouter(tags=["websocket"])


@router.websocket("/ws")
async def websocket_global(websocket: WebSocket):
    """Global WebSocket — receives all events."""
    await ws_manager.connect(websocket)
    # Send an immediate welcome frame so clients know the channel is live
    try:
        await websocket.send_json({
            "event_type": "CONNECTED",
            "channel": "global",
            "timestamp": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc).isoformat(),
        })
        while True:
            data = await websocket.receive_text()
            # Client can send pings or filter requests
            if data == "ping":
                await websocket.send_json({"event_type": "PONG"})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@router.websocket("/ws/missions/{mission_id}")
async def websocket_mission(websocket: WebSocket, mission_id: str):
    """Mission-specific WebSocket — receives events for one mission."""
    await ws_manager.connect(websocket, mission_id=mission_id)
    # Send an immediate ack + replay the current mission state so late
    # subscribers get context instead of silence.
    try:
        from datetime import datetime, timezone
        from app.core.database import async_session
        from app.services.mission import get_mission

        ack = {
            "event_type": "CONNECTED",
            "channel": "mission",
            "mission_id": mission_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        try:
            async with async_session() as db:
                mission = await get_mission(db, mission_id)
                if mission:
                    ack["mission_status"] = mission.status
                    ack["objective"] = mission.objective
                    ack["total_tasks"] = mission.total_tasks
                    ack["completed_tasks"] = mission.completed_tasks
                    analysis = (mission.metadata_ or {}).get("analysis") if mission.metadata_ else None
                    if analysis:
                        ack["analysis_summary"] = analysis.get("summary")
                        ack["total_findings"] = analysis.get("total_findings")
                else:
                    ack["mission_status"] = "NOT_FOUND"
        except Exception:
            pass  # ack without state if DB hiccup — channel is still live

        await websocket.send_json(ack)
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"event_type": "PONG", "mission_id": mission_id})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, mission_id=mission_id)

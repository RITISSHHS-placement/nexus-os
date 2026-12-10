"""Notifications service."""
from uuid import uuid4
from datetime import datetime, timezone


class NotificationService:
    def __init__(self):
        self._notifications: list[dict] = []

    async def send(self, user_id: int, title: str, message: str,
                   notification_type: str = "INFO", metadata: dict = None):
        notification = {
            "id": str(uuid4()),
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": notification_type,
            "metadata": metadata or {},
            "read": False,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._notifications.append(notification)
        return notification

    def get_user_notifications(self, user_id: int, unread_only: bool = False) -> list[dict]:
        return [
            n for n in self._notifications
            if n["user_id"] == user_id and (not unread_only or not n["read"])
        ]

    def mark_read(self, notification_id: str):
        for n in self._notifications:
            if n["id"] == notification_id:
                n["read"] = True
                return True
        return False


notification_service = NotificationService()

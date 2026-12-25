"""
    CRUD service for notifications
"""

import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database.database import get_db, SessionLocal
from app.core.database.models import Notification
from app.core.database.schemas import NotificationDTO


class NotificationService:
    """ CRUD class for creating/getting/updating/deleting notifications """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def create(self, notification_dto: NotificationDTO):
        """ add a new notification to the database """
        print(f"Creating new notification ({notification_dto.message})")

        with self._session_factory() as db:
            # Create the notification model object
            notification = Notification(**notification_dto.model_dump())

            db.add(notification)          # Stage for INSERT
            db.commit()           # Execute INSERT
            db.refresh(notification)      # Reload from DB (get auto-generated ID)
            return notification

        return None


    def get_all(self):
        """ Get all notifications """
        with self._session_factory() as db:
            return db.query(Notification).order_by(Notification.id.asc()).all()

    
    def get(self, notification_id: int):
        """ Get notification with id """
        with self._session_factory() as db:
            db.get(Notification, id)
        return None


_notification_service: Optional[NotificationService] = None

def get_notification_service() -> NotificationService:
    """Get the global NotificationService instance"""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
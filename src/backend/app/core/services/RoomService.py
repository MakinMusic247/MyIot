"""
    CRUD service for rooms
"""

import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database.database import get_db, SessionLocal
from app.core.database.models import Room
from app.core.database.schemas import RoomCreateDTO, RoomOutDTO


class RoomService:
    """ CRUD class for creating/getting/updating/deleting rooms """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def create(self, room_dto: RoomCreateDTO):
        """ add a new room to the database """
        print(f"Creating new room (name={room_dto.name})")

        with self._session_factory() as db:
            # Create the room model object
            room = Room(
                name=room_dto.name,
            )

            db.add(room)          # Stage for INSERT
            db.commit()           # Execute INSERT
            db.refresh(room)      # Reload from DB (get auto-generated ID)
            return room

        return None


    def get_all(self):
        """ Get all rooms """
        with self._session_factory() as db:
            return db.query(Room).order_by(Room.id.asc()).all()

    
    def get(self, room_id: int):
        """ Get room with id """
        with self._session_factory() as db:
            db.get(Room, id)
        return None


_room_service: Optional[RoomService] = None

def get_room_service() -> RoomService:
    """Get the global RoomService instance"""
    global _room_service
    if _room_service is None:
        _room_service = RoomService()
    return _room_service
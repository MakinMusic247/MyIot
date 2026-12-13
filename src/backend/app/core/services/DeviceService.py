"""
    CRUD service for devices
"""

import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database.database import get_db, SessionLocal
from app.core.database.models import Device, Telemetry
from app.core.database.schemas import DeviceCreateDTO, DeviceOutDTO, DeviceUpdateDTO
from app.core.services.RoomService import RoomService, get_room_service


class DeviceService:
    """ CRUD class for creating/getting/updating/deleting devices """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def create(self, device_dto: DeviceCreateDTO):
            """ add a new device to the database """
            print(f"Creating new device (id={device_dto.device_id}, name={device_dto.name})")

            with self._session_factory() as db:

                if self.get(device_dto.device_id):
                    print(f"device {device_dto.device_id} already exists")
                    return None

                # TODO: check the room is valid - create RoomService
                if device_dto.room_id is not None and get_room_service().get(device_dto.room_id) is None:
                    print(f"Error: room_id not found")
                    return

                # Create the device model object
                device = Device(
                    device_id=device_dto.device_id,
                    name=device_dto.name,
                    ip=device_dto.ip,
                    room_id=device_dto.room_id,
                    inputs=[i.model_dump() for i in device_dto.inputs],
                    outputs=[o.model_dump() for o in device_dto.outputs],
                )

                db.add(device)          # Stage for INSERT
                db.commit()             # Execute INSERT
                db.refresh(device)      # Reload from DB (get auto-generated ID)
                return device

            return None


    def get_all(self):
        """ Get all devices """
        with self._session_factory() as db:
            return db.query(Device).order_by(Device.id.asc()).all()

    
    def get(self, device_id: str):
        """ Get device with device_id """
        with self._session_factory() as db:
            statement = select(Device).where(Device.device_id == device_id)
            result = db.execute(statement)
            device = result.scalars().all()
            if not device:
                print("device not found")
                return None
            return device
        return None


_device_service: Optional[DeviceService] = None

def get_device_service() -> DeviceService:
    """Get the global DeviceService instance"""
    global _device_service
    if _device_service is None:
        _device_service = DeviceService()
    return _device_service
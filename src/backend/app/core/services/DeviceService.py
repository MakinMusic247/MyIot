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


class DeviceService:
    """ CRUD class for creating/getting/updating/deleting devices """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def create(self, device: Device):
        """ add a new device to the database """

        with self._session_factory() as db:
            existing = db.query(Device).filter(
                (Device.name == device.name) | (Device.device_id == device.device_id)
            ).first()
            
            if existing:
                print("device already exists")
                return None
            
            # Create new device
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
        """ Get a device by device_id """
        with self._session_factory() as db:
            device = self.db.get(Device, device_id)  # Fast lookup by primary key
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
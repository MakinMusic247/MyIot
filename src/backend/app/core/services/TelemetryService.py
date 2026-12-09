"""
    CRUD service for devices
"""

import datetime
from sqlalchemy import select, update, delete, insert
from sqlalchemy.orm import Session
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.dialects.postgresql import insert as _pg_insert
from typing import Optional

from app.core.database.database import get_db, SessionLocal
from app.core.database.models import Device, Telemetry
from app.core.database.schemas import DeviceCreateDTO, DeviceOutDTO, DeviceUpdateDTO, TelemetryDTO


class TelemetryService:
    """ CRUD class for creating/getting/updating/deleting device telemetry """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def add(self, telemetry: TelemetryDTO):
        """ add a new device to the database """
        device_id = telemetry.device_id
        data = telemetry.data

        # extract and parse each row of data from the telemetry
        samples = [
            {
                "device_id": device_id,
                "ts": d.ts,
                "metric": d.metric,
                "value": d.value,
                "unit": d.unit
            }
            for d in data
        ]

        if not samples:
            return

        statement = insert(Telemetry).values(samples).on_conflict_do_nothing(index_elements=["device_id", "metric", "ts"])
        with self._session_factory() as db:
            db.execute(statement)
            db.commit()

        return telemetry


    def get_all(self):
        """ Get all telemetry """
        with self._session_factory() as db:
            return db.query(Telemetry).order_by(Telemetry.id.asc()).all()


    # def get_by_date(self, start_date: datetime, end_date: datetime):
    #     """ Get all telemetry within a date range """
    #     statement = select(Telemetry).where(Telemetry.data[0].created_at.between(start_date, end_date))
    #     return self.db.scalars(statement).all()


    def get(self, device_id: str):
        """ Get all telemetry for a device_id """
        with self._session_factory() as db:
            statement = select(Telemetry).where(Telemetry.device_id == device_id)
            result = db.execute(statement)
            telemetry = result.scalars().all()
            if not telemetry:
                print("telemetry for device not found")
                return None
            return telemetry
        return None



_telemetry_service: Optional[TelemetryService] = None

def get_telemetry_service() -> TelemetryService:
    """Get the global TelemetryService instance"""
    global _telemetry_service
    if _telemetry_service is None:
        _telemetry_service = TelemetryService()
    return _telemetry_service
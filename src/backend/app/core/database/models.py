'''
    Object models for the ORM (SqlAlchemy). These schemas are used internally by the database (LiteDB or PostGres). For API schemas see ./schemas.py
    Reference: 
        https://docs.sqlalchemy.org/en/21/tutorial/metadata.html
        https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''


from sqlalchemy import JSON, Column, Integer, String, DateTime, Boolean, Float, UniqueConstraint, PrimaryKeyConstraint, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from . import Base
from typing import Optional, List
from datetime import datetime, timezone

''' 
    Device class for IoT device registration
'''
class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    device_id: Mapped[str] = mapped_column(nullable=False, unique=True, index=True)
    name: Mapped[Optional[str]] = mapped_column(String(100))
    ip: Mapped[Optional[str]]

    # Create a relationship between the device and the room it is placed in. 1 room has many devices
    room_id: Mapped[Optional[int]] = mapped_column(ForeignKey("rooms.id", ondelete="SET NULL"), index=True)
    room: Mapped["Room | None"] = relationship(back_populates="devices") 

    # inputs (sensors) and outputs (actuators)
    inputs: Mapped[Optional[List[dict]]]  = mapped_column(JSON, default=list)
    outputs: Mapped[Optional[List[dict]]] = mapped_column(JSON, default=list)

    created_at: Mapped[datetime]        # datetime that device was registered
    last_updated: Mapped[datetime]      # datetime that device was last connected
    is_active: Mapped[bool]             # is the device currently actively used
    


class Telemetry(Base):
    __tablename__ = "telemetry"

    time = Column(DateTime(timezone=True), nullable=False) # time of the data
    device_id = Column(String(255), nullable=False) # unique device id
    metric = Column(String(100), nullable=False) # type of metric (e.g. temperature, humidity)
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=True)

    # want to query by time/device/metric type - set these as indexes
    __table_args__ = (
        PrimaryKeyConstraint("time", "device_id", "metric"),
    )



class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String(100), unique=True)

    devices: Mapped[List["Device"]] = relationship(back_populates="room")
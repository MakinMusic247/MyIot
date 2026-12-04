'''
    Object models for the ORM (SqlAlchemy). These schemas are used internally by the database (LiteDB or PostGres). For API schemas see ./schemas.py
    Reference: 
        https://docs.sqlalchemy.org/en/21/tutorial/metadata.html
        https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''


from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, UniqueConstraint, PrimaryKeyConstraint, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from . import Base
from schemas import DeviceInput, DeviceOutput
from typing import Optional, List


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

    inputs: Mapped[Optional[List[DeviceInput]]]
    outputs: Mapped[Optional[List[DeviceOutput]]]

    
    
    # id = Column(Integer, primary_key=True, index=True) # primary key
    # device_id = Column(String(255), nullable=False, unique=True, index=True) # device_id (unique to each IoT device)
    # name = Column(String(50), nullable=False, unique=True, index=False) # name of the device - can be anything
    # # manufacturer = Column(String(100), nullable=True, unique=False, index=False) # device manufacturer (e.g. Espressif)
    # created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False) # datetime that device was registered
    # last_updated = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # is_active = Column(Boolean, nullable=False, default=True) # is the device currently actively used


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
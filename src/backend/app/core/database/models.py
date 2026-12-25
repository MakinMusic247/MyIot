'''
    Object models for the ORM (SqlAlchemy). These schemas are used internally by the database (LiteDB or PostGres). For API schemas see ./schemas.py
    Reference: 
        https://docs.sqlalchemy.org/en/21/tutorial/metadata.html
        https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''


from sqlalchemy import JSON, Column, Integer, String, DateTime, Boolean, Float, UniqueConstraint, PrimaryKeyConstraint, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from . import Base
from typing import Optional, List
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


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

    created_at: Mapped[datetime] = mapped_column(default=utcnow)        # datetime that device was registered
    last_updated: Mapped[datetime] = mapped_column(default=utcnow)      # datetime that device was last connected
    is_active: Mapped[bool] = mapped_column(default=True)               # is the device currently actively used
    


class Telemetry(Base):
    __tablename__ = "telemetry"

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[str] = mapped_column(String(255), nullable=False) # unique device id

    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    metric: Mapped[str] = mapped_column(String(64))       
    value: Mapped[float]               
    unit: Mapped[str | None] = mapped_column(String(16))

    __table_args__ = (
        UniqueConstraint("device_id", "metric", "ts", name="uq_telemetry_sample"),
        Index("ix_telemetry_device_ts", "device_id", "ts"),
    )            



class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    devices: Mapped[List["Device"]] = relationship(back_populates="room", lazy="joined")


class Rule(Base):
    __tablename__ = "rules"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(300))
    label: Mapped[Optional[str]] = mapped_column(String(300))
    
    device_ids: Mapped[List[str]] = mapped_column(JSON, default=list)
    metric: Mapped[str] = mapped_column()
    operator: Mapped[str] = mapped_column()
    threshold: Mapped[int] = mapped_column()
    window_seconds: Mapped[Optional[int]] = mapped_column(default=1)
    cooldown_seconds: Mapped[Optional[int]] = mapped_column(default=1)

    severity: Mapped[str | None] = mapped_column()
    actions: Mapped[Optional[List[dict]]]  = mapped_column(JSON, default=list)

    created_at: Mapped[datetime] = mapped_column(default=utcnow)



class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True)

    message: Mapped[Optional[str]] = mapped_column(String(300))     # the notification message

    context_id: Mapped[Optional[int]] = mapped_column()             # id of the sender/trigger
    context_type: Mapped[Optional[str]] = mapped_column()           # type of the sender/trigger (e.g. device, rule, room, etc)

    created_at: Mapped[datetime] = mapped_column(default=utcnow)    # time created
    read_at: Mapped[datetime | None] = mapped_column()              # None if not read


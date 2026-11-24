'''
    Object models for FastAPI / PostgreSQL
    Reference: https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''


from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, UniqueConstraint, PrimaryKeyConstraint
from sqlalchemy.sql import func
from . import Base


''' 
    Device class for IoT device registration
'''
class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True) # primary key
    device_id = Column(String(255), nullable=False, unique=True, index=True) # device_id (unique to each IoT device)
    name = Column(String(50), nullable=False, unique=True, index=False) # name of the device - can be anything
    manufacturer = Column(String(100), nullable=True, unique=False, index=False) # device manufacturer (e.g. Espressif)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False) # datetime that device was registered
    is_active = Column(Boolean, nullable=False, default=True) # is the device currently actively used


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

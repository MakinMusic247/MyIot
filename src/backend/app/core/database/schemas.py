'''
    Object schemas for FastAPI. These are the classes that are published to the API swagger docs, while the classes for the database models are found in ./models
    DTOs (Data Transfer Objects) are used to only expose the relevant properties for the GET/PUT/POST API requests
    References: 
        https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
        https://www.geeksforgeeks.org/python/sqlalchemy-mapping-python-classes/
'''

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from datetime import datetime


#################################################################################################################
# Device schemas

class DeviceStatus(str, Enum):
    """Status of IoT devices"""
    PENDING = "pending"     # device has connected but not approved by user
    ACTIVE = "active"       # device has connected and is approved
    DELETED = "deleted"     # device is deleted


class DeviceAction(BaseModel):
    id: int          # id of action (must be unique)
    name: str        # label for action e.g. "on", "off", "timer" etc


class DeviceInput(BaseModel):
    """Schema for a device's inputs (sensor, unit)"""
    sensor: str     # Name of the sensor (e.g. "DHT22")
    metric: str     # Type of measurement (e.g. "Temperature")
    unit: str       # Unit of measurement (e.g. "°C")    

class DeviceOutput(BaseModel):
    """Schema for a device's outputs (e.g. airconditioner remote control)"""
    output: str                                                     # Name of the output (e.g. "Airconditioner")
    actions: list[DeviceAction] = Field(default_factory=list)       # List of actions (e.g. "on", "off", "timer") 
      


# Device Data Transfer Objects (DTOs). Exposed in API swagger doc. Only expose properties that are needed by the API. Internal database schema (./models.py) are kept hidden

class DeviceCreateDTO(BaseModel):
    """Schema for creating a device."""
    device_id: str = Field(min_length=1, max_length=255)        # unique id of the device
    name: str = Field(min_length=3, max_length=50)              # name of the device
    ip: str | None = None                                       # IP address of device
    inputs: list[DeviceInput] = Field(default_factory=list)     # list of device inputs (sensors)
    outputs: list[DeviceOutput] = Field(default_factory=list)   # list of device outputs (actuators)
    room_id: int | None = None


class DeviceUpdateDTO(BaseModel):
    """Schema for updating a device (all fields optional)."""
    name: str | None = Field(default=None, min_length=3, max_length=50)
    inputs: list[DeviceInput] = Field(default_factory=list)     # list of device inputs (sensors)
    outputs: list[DeviceOutput] = Field(default_factory=list)   # list of device outputs (actuators)
    room_id: int | None = None


class DeviceOutDTO(BaseModel):
    """Schema for device responses."""
    model_config = ConfigDict(from_attributes=True)         # Allows building the DTO from the base Device model

    device_id: str = Field(min_length=1, max_length=255)    # unique id of the device
    name: str = Field(min_length=3, max_length=50)          # name of the device
    inputs: list[DeviceInput] | None                        # list of device inputs (sensors)
    outputs: list[DeviceOutput] | None                      # list of device outputs (actuators)
    room_id: int | None                                     # room that the device is in 
    created_at: object                                      # datetime the device was first connected
    last_updated: object                                    # datetime the device was last connected
    is_active: bool                                         # if the device is currently connected 



#################################################################################################################
# Telemetry schemas


class TelemetryData(BaseModel):
    """Telemetry data from a sensor"""
    ts: datetime            # Datetime of telemetry
    metric: str | None      # telemetry metrics (e.g. "temperature", "humidity")
    value: float            # telemetry values  (e.g. 22.5, "63")
    unit: str | None        # telemetry units   (e.g. "°C", "%")
    


class TelemetryDTO(BaseModel):
    """Telemetry from an IoT device"""
    device_id: str = Field(min_length=1, max_length=255)        # unique id of the device
    data: list[TelemetryData]  = Field(default_factory=list)    # list of telemetry data (can be multiple sensors/samples from the same device)


class TelemetryOutDTO(BaseModel):
    """Telemetry data from a sensor"""
    model_config = ConfigDict(from_attributes=True)

    device_id: str = Field(min_length=1, max_length=255)
    ts: datetime            # Datetime of telemetry
    metric: str | None      # telemetry metrics (e.g. "temperature", "humidity")
    value: float            # telemetry values  (e.g. 22.5, "63")
    unit: str | None        # telemetry units   (e.g. "°C", "%")




class Action(BaseModel):
    """Action to send to an IoT device"""
    device_id: str = Field(min_length=1, max_length=255)    # unique id of the device
    time: object                                            # Datetime of telemetry
    name: str | None                                        # name of action to be performed (e.g. "on")
    value: str | None                                       # value to send to the device (e.g. "1 hour")



#################################################################################################################
# Room schemas

class RoomCreateDTO(BaseModel):
    """Schema for creating a room."""
    name: str = Field(min_length=1, max_length=100) # name of the room


class RoomOutDTO(BaseModel):
    """Schema for getting a room."""
    id: int
    name: str = Field(min_length=1, max_length=100)         # name of the room
    created_at: object
    device_ids: list[str] = Field(default_factory=list)     # list of device_ids connected to the room
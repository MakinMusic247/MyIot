'''
    Object schemas for FastAPI. These are the classes that are published to the API swagger docs, while the classes for the database models are found in ./models
    DTOs (Data Transfer Objects) are used to only expose the relevant properties for the GET/PUT/POST API requests
    References: 
        https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
        https://www.geeksforgeeks.org/python/sqlalchemy-mapping-python-classes/
'''

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_serializer
from enum import Enum
from datetime import datetime, timezone
from app.core.database.models import utcnow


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
    # inputs: list[DeviceInput] = Field(default_factory=list)     # list of device inputs (sensors)
    # outputs: list[DeviceOutput] = Field(default_factory=list)   # list of device outputs (actuators)
    room_id: int | None = None


class DeviceOutDTO(BaseModel):
    """Schema for device responses."""
    model_config = ConfigDict(from_attributes=True)         # Allows building the DTO from the base Device model

    device_id: str = Field(min_length=1, max_length=255)    # unique id of the device
    name: str = Field(max_length=100)                       # name of the device
    inputs: list[DeviceInput] | None                        # list of device inputs (sensors)
    outputs: list[DeviceOutput] | None                      # list of device outputs (actuators)
    room_id: int | None                                     # room that the device is in 
    created_at: datetime = Field(default_factory=utcnow)                                      # datetime the device was first connected
    last_updated: datetime = Field(default_factory=utcnow)                                    # datetime the device was last connected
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

    # ensure that timestamp field contains timezone information (stripped by LiteDB)
    @field_serializer("ts")
    def _ts_utc(self, v: datetime) -> str:
        if v.tzinfo is None:
            v = v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")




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



#################################################################################################################
# Rule schemas

class RuleSeverity(str, Enum):
    """Severity of Rules"""
    LOW = "low"
    MEDUIM = "medium"
    HIGH = "high"

class RuleActionType(str, Enum):
    """Rule Action Types"""
    NONE = "none"
    ALERT = "alert"     # create an alert (notification/email/message etc)
    ACTION = "action"   # trigger an action (turn on actuator etc)

class RuleAlertChannel(str, Enum):
    """Channels to alert of rule condition being matched"""
    NONE = "none"
    NOTIFICATION = "notification"
    EMAIL = "email"
    MESSAGE = "message"

class Operator(str, Enum):
    """Operator types for rules ( '>' | '<' | '>=' | '<=' | '=' | '!=' )"""
    GREATER_THAN = ">"
    LESS_THAN = "<"
    GREATER_THAN_OR_EQUAL_TO = ">="
    LESS_THAN_OR_EQUAL_TO = "<="
    EQUAL = "="
    NOT_EQUAL = "!="



class RuleAction(BaseModel):
    type: RuleActionType = Field(default=RuleActionType.NONE)
    alert_channel: RuleAlertChannel = Field(default=RuleAlertChannel.NONE)
    rule_id: int | None
    action_id: int | None



class RuleDTO(BaseModel):
    """Schema for creating a rule."""
    model_config = ConfigDict(from_attributes=True)                 # Allows building the DTO from the base model

    id: int | None = Field(default=None)
    name: str = Field(min_length=1, max_length=100)                 # name of the rule
    description: str | None = Field(max_length=300)                 # description
    label: str | None = Field(max_length=300)                       # a label for notification/alerts if rule condition met

    device_ids: list[str] | None = Field(default_factory=list)      # list of device ids that trigger the rule
    metric: str = Field()                                           # the metric to track (e.g. temperature, humidity) 
    operator: Operator = Field(default=Operator.EQUAL)              # operator that compares actual value to threshold 
    threshold: int = Field()                                        # threshold value to compare to actual
    window_seconds: int = Field(default=1)                          # how long the condition persists before action
    cooldown_seconds: int = Field(default=1)                        # minimum time between repeated alerts for the same rule

    severity: str | None = Field(default="low")                     # level of severity
    actions: list[RuleAction]                                       # list of actions to undertake

    created_at: datetime = Field(default_factory=utcnow) #object | None = Field(default=None)



#################################################################################################################
# Notification schemas

class NotificationDTO(BaseModel):
    """Notification schema"""
    model_config = ConfigDict(from_attributes=True)                 # Allows building the DTO from the base model

    id: int | None = Field(default=None)

    message: str = Field(min_length=1, max_length=300)              # the notification message

    context_id: int | None = Field()                                # id of the sender/trigger
    context_type: str | None = Field()                              # type of the sender/trigger (e.g. device, rule, room, etc)

    created_at: datetime = Field(default_factory=utcnow)            # time created
    read_at: datetime | None = None                                                 # None if not read
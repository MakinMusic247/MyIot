'''
    Event object model. Defines the payload and context of each event
'''

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import List
import uuid

from app.core.EventBus import Event


@dataclass
class BaseEvent:
    """Base class with common event attributes"""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_event(self) -> Event:
        """Convert to Event object for the bus"""
        return Event(
            event_type=self.__class__.__name__,
            payload=asdict(self),
            event_id=self.event_id,
            timestamp=self.timestamp
        )



@dataclass
class DeviceConnectedEvent(BaseEvent):
    """ Event triggered by a device connecting """
    device_id: str = ""     # unique device_id of the connecting device
    raw_message: str = ""   # raw json message with device metadata


@dataclass
class DeviceTelemetryEvent(BaseEvent):
    """ Event triggered by new device telemetry """
    device_id: str = ""     # unique device_id of the device sending telemetry
    raw_telemetry: str = "" # raw json string with telemetry



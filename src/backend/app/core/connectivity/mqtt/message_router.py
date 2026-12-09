
from dataclasses import dataclass
from datetime import datetime, timezone
import json, logging, queue
from enum import Enum
from typing import Optional
from app.core.EventBus import EventBus, Event, get_event_bus
from app.core.EventHandlers import DeviceTelemetryService
from app.core.Event import DeviceConnectedEvent, DeviceTelemetryEvent

logger = logging.getLogger(__name__)

class Topics(str, Enum):
    """MQTT topics"""
    HELLO = "hello"
    TELEMETRY = "telemetry"


'''
    Routes messages between the MQTT broker and the database
'''
class MessageRouter():

    MAX_BATCH_SIZE = 100    # maximum size of MQTT message queue before writing to DB
    FLUSH_PERIOD = 60       # period (s) to flush the current queue


    def __init__(self, max_batch_size = 100, flush_period = 60):
        self.queue: queue.Queue[MQTTMessage] = queue.Queue(maxsize=1000) # queue to process the MQTT messages


    async def submit(self, topic: str, payload: str):
        '''
        read the incoming message and store in the database. Use the topic to determine the correct table
        '''

        print(f"message router received message topic: {topic}, payload: {payload}")
        logger.info(f"message router received message topic: {topic}, payload: {payload}")

        # Get the topic (e.g. devices/{id}/{topic name})
        # if topic is device/{id}/hello --> trigger the DeviceService.on_device_connected() method
        # if topic is device/{id}/telemetry --> trigger DeviceService.on_device_telemetry()
        root, id, end = self.parse_topic(topic)
        if root == "devices":
            print("devices root topic")
            if not id:
                logger.warning(f"device id required in topic")
                print(f"device id required in topic")
                return
            else:
                print("reading end topic")
                # hello message - initial device connection
                if end == Topics.HELLO:
                    print("topic == hello")
                    # publish a device connected event
                    event = DeviceConnectedEvent(device_id=id, raw_message=payload)
                    await get_event_bus().publish(event.to_event())
                elif end == Topics.TELEMETRY:
                    print("topic == telemetry")
                    # publish a device connected event
                    event = DeviceTelemetryEvent(device_id=id, raw_telemetry=payload)
                    await get_event_bus().publish(event.to_event())
                else:
                    logger.warning(f"No downstream events found")

        else:
            logger.warning(f"Topic \'{root}\' not found")


    
    def parse_message(self, payload: str):
        '''
        read the incoming message
        '''
        pass


    def parse_topic(self, topic: str):
        '''
        split the MQTT topic
        '''
        topic_path = topic.split('/')
        root = topic_path[0]
        end = topic_path[-1]
        id = None
        if len(topic_path) == 3: # format devices/{id}/topic
            id = topic_path[1]

        print(root, id, end)
        return root, id, end



_message_router: Optional[MessageRouter] = None


def get_message_router() -> MessageRouter:
    """Get the global UIService instance"""
    global _message_router
    if _message_router is None:
        _message_router = MessageRouter()
    return _message_router


@dataclass
class MQTTMessage:
    topic: str
    payload: bytes
    received_at: datetime
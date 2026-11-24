
from dataclasses import dataclass
from datetime import datetime, timezone
import json, logging, queue


log = logging.getLogger(__name__)


'''
    Routes messages between the MQTT broker and the database
'''
class MessageRouter():

    MAX_BATCH_SIZE = 100    # maximum size of MQTT message queue before writing to DB
    FLUSH_PERIOD = 60       # period (s) to flush the current queue


    def __init__(self, max_batch_size = 100, flush_period = 60):
        self.queue = queue.Queue[MQTTMessage] = queue.Queue(maxsize=1000) # queue to process the MQTT messages


    def submit(self, topic: str, payload: str):
        '''
        read the incoming message and store in the database. Use the topic to determine the correct table
        '''



        pass

    
    def parse_message(self, payload: str):
        '''
        read the incoming message
        '''
        pass


    def parse_topic(self, topic: str):
        '''
        split the MQTT topic
        '''
        
        pass



@dataclass
class MQTTMessage:
    topic: str
    payload: bytes
    received_at: datetime
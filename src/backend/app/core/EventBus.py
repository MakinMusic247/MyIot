'''
    Main EventBus class that handles packaging and distributing events between publishers and subscribers. 
    Structure: 
    bus.subscribe(event_name): subscribe to an event of a given event name
    bus.unsubscribe(event_name): unsubscribe from event for a particular listener
    bus.publish(event_name, payload): publish an event to the bus with a given payload

    subscribers dict:
    self.subscribers = {
        "event_name_1": { subscriber_1, subscriber_2, ... },
        "event_name_2": { subscriber_1, subscriber_3, subscriber_4, ... },
        ...
    }

    To ensure that Events are not blocking the main thread we use asyncio to create tasks for each event.

    References:
        https://docs.python.org/3/library/asyncio.html
        https://realpython.com/async-io-python/
        https://oneuptime.com/blog/post/2026-01-25-event-bus-asyncio-python/view
'''

import asyncio
from typing import Callable, DefaultDict, List, Dict, Any, Coroutine, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid
import logging


logger = logging.getLogger(__name__)


@dataclass
class Event:
    """ Event base class """
    event_type: str             # name of the event e.g. "user_created_event" 
    payload: Dict[str, Any]     # event data payload
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))        # unique event uuid
    timestamp: datetime = field(default=lambda: datetime.now(timezone.utc)) # event time created
    metadata: Dict[str, Any] = field(default_factory=dict)                  # event metadata



# handlers are an object/function/class method that is callable
EventHandler = Callable[[Event], Coroutine[Any, Any, None]]


class EventBus:
    """ Publish and subscribe to async events for communication between services """

    def __init__(self):
        # Map event types to list of handlers
        self._handlers: Dict[str, List[EventHandler]] = {}
        # Lock for coordinating handler registration between asyncio tasks
        self._lock = asyncio.Lock()

    async def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """Subscribe a handler to an event type"""
        async with self._lock:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)
            logger.info(f"Handler subscribed to '{event_type}'")

    async def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """Unsubscribe a handler from an event type"""
        async with self._lock:
            if event_type in self._handlers and handler in self._handlers[event_type]:
                self._handlers[event_type].remove(handler)
                logger.info(f"Handler unsubscribed from '{event_type}'")

    async def publish(self, event: Event) -> None:
        """Publish an event to all subscribed handlers"""
        async with self._lock:
            handlers = self._handlers.get(event.event_type, []).copy()

        if not handlers:
            logger.debug(f"No handlers for event type: {event.event_type}")
            return

        logger.info(f"Publishing event {event.event_id} ({event.event_type}) to {len(handlers)} handlers")

        # Run all handlers concurrently
        tasks = [handler(event) for handler in handlers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Log any errors
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Handler error for event {event.event_id}: {result}")

    def publish_sync(self, event: Event) -> None:
        """Schedule an event publish from code running inside the event loop"""
        asyncio.create_task(self.publish(event))



# Singleton instance for application-wide event bus
_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Get the global event bus instance"""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus




# class EventBus:
#     """ Publish and subscribe to events """

#     def __init__(self):
#         """ Initialize a new EventBus """
#         print("Initializing new Event Bus")
#         self.subscribers = {} # dictionary of listeners added to the bus
#         self.handlers: DefaultDict[str, List[Callable]] = DefaultDict(list)


#     def subscribe(self, event_name, subscriber):
#         ''' Subscribe an event subscriber '''
#         print("Subscribing to event", event_name)

#         # Add the subscriber to the list
#         if not self.subscribers.get(event_name):
#              self.subscribers[event_name] = {subscriber}
#         else:
#              self.subscribers[event_name].add(subscriber)


    
#     def unsubscribe(self, event_name, subscriber):
#         ''' unsubscribe an eent listener '''
#         print("Unsubscribing from event", event_name)
#         self.subscribers[event_name].remove(subscriber) # remove the subscriber


#     def publish(self, event_name, event):
#         ''' Publish an event '''
#         print("Publishing event", event_name)
#         subscribers = self.subscribers.get(event_name, []) # get the subscribers to the event
#         # create a task to send event to the subscriber
#         for subscriber in subscribers:
#              asyncio.create_task(subscriber(event))
    


    

    

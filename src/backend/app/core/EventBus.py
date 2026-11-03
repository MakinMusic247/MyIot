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

    To ensure that Events are not blocking the main thread we use asyncio to create tasks for each event
'''

import asyncio
from typing import Callable, DefaultDict, List


class EventBus:
    """ Publish and subscribe to events """

    def __init__(self):
        """ Initialize a new EventBus """
        print("Initializing new Event Bus")
        self.subscribers = {} # dictionary of listeners added to the bus
        self.handlers: DefaultDict[str, List[Callable]] = DefaultDict(list)


    def subscribe(self, event_name, subscriber):
        ''' Subscribe an event subscriber '''
        print("Subscribing to event", event_name)

        # Add the subscriber to the list
        if not self.subscribers.get(event_name):
             self.subscribers[event_name] = {subscriber}
        else:
             self.subscribers[event_name].add(subscriber)


    
    def unsubscribe(self, event_name, subscriber):
            ''' unsubscribe an eent listener '''
            print("Unsubscribing from event", event_name)
            self.subscribers[event_name].remove(subscriber) # remove the subscriber


    def publish(self, event_name, event):
        ''' Publish an event '''
        print("Publishing event", event_name)
        subscribers = self.subscribers.get(event_name, []) # get the subscribers to the event
        # create a task to send event to the subscriber
        for subscriber in subscribers:
             asyncio.create_task(subscriber(event))
    


    

    

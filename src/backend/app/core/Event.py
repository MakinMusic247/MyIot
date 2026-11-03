'''
    Event object model. Defines the payload and context of each event
'''

import Context


class EventType:
    """  """


class Event:
    """ Event model. Describes the properties sent with every event on the Event Bus """
    def __init__(self, payload:dict, context: Context):
        self.payload = payload
        self.context = context







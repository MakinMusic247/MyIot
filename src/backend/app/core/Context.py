class Context:
    """ Context of a given Event message. Contains device_id 
        device_id: unique id of the device (e.g. ESP32)
        parent_id: 
    """
    def __init__(self, device_id:str, parent_id:str, context_type:str):
            self.device_id = device_id
            self.parent_id = parent_id
""" 
    EventHandler services
    Async functions that process events
"""


import asyncio
import logging
import json
from typing import Dict, Any

from app.core.EventBus import Event
from app.core.connectivity.ui.ui_service import UIService, get_ui_service


logger = logging.getLogger(__name__)



class DeviceService:
    """ Handles device-related events - initial registration, telemetry, actions """

    def __init__(self, loop: asyncio.AbstractEventLoop):
        self._event_loop = loop # lets the service use FastAPIs running event loop
        self._ui_service = get_ui_service()


    async def on_device_connected(self, event:Event) -> None:
        """ initial device connection - check if already exists or add to database with status = pending """
        payload = event.payload
        device_id = payload.get("device_id")

        logger.info(f"Device with {device_id} connected. Checking if registered")

        # TODO: check device in database and add if not already exists

    
    async def on_device_telemetry(self, event:Event) -> None:
        """ receive telemetry from device """
        print(f"Telemetry received from device")
        payload = event.payload
        device_id = payload.get("device_id")
        telemetry = payload.get("raw_telemetry")

        logger.info(f"Telemetry received from device {device_id}")
        print(f"Telemetry received from device {device_id}: {telemetry}")

        # broadcast the server-sent event to connected web clients
        await self._ui_service.broadcast_sse(telemetry)
        




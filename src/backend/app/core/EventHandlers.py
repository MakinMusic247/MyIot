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
from app.core.services.TelemetryService import TelemetryService, get_telemetry_service
from app.core.services.DeviceService import DeviceService, get_device_service
from app.core.database.models import Telemetry
from app.core.database.schemas import TelemetryDTO, DeviceCreateDTO

logger = logging.getLogger(__name__)



class DeviceTelemetryService:
    """ Handles device-related events - initial registration, telemetry, actions """

    def __init__(self, loop: asyncio.AbstractEventLoop):
        self._event_loop = loop # lets the service use FastAPIs running event loop
        self._ui_service = get_ui_service()


    async def on_device_connected(self, event:Event) -> None:
        """ initial device connection - check if already exists or add to database with status = pending """
        try:
            payload = event.payload
            print("device connected: ", payload)
            device_id = payload.get("device_id")
            message = payload.get("raw_message")

            logger.info(f"Device with {device_id} connected. Checking if registered")
            print(f"Device with {device_id} connected. Checking if registered")
            print("message: ", message)

            existing = get_device_service().get(device_id)
            if existing:
                logger.info(f"Device {device_id} already exists")
                print(f"Device {device_id} already exists")
                return None

            # convert payload raw json into json object --> DeviceCreateDTO
            data_dict = json.loads(message)
            device = DeviceCreateDTO(**data_dict)
            
            new_device = get_device_service().create(device)
            print(f"Device created: {new_device}")
            return new_device
        
        except Exception as ex:
            logger.error(f"Error: {ex}")

        return None

    
    async def on_device_telemetry(self, event:Event) -> None:
        """ receive telemetry from device """
        print(f"Telemetry received from device")

        try:
            payload = event.payload
            device_id = payload.get("device_id")
            raw_telemetry = payload.get("raw_telemetry")

            logger.info(f"Telemetry received from device {device_id}")
            print(f"Telemetry received from device {device_id}: {raw_telemetry}")

            # Add telemetry to database
            try:
                telemetry = TelemetryDTO.model_validate_json(raw_telemetry)
                await asyncio.to_thread(
                    get_telemetry_service().add,
                    telemetry,
                )
            except Exception as ex:
                print("Error saving telemetry:", ex)

            # broadcast the server-sent event to connected web clients
            await self._ui_service.broadcast_sse(raw_telemetry)
        except Exception as ex:
            print("Error:", ex)
        




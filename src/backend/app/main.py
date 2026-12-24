import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status, Request, APIRouter, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import paho.mqtt.client as mqtt
from contextlib import asynccontextmanager
import asyncio
import uuid
from datetime import datetime

from app.core.database.database import SessionLocal, get_db
from app.core.database.models import Device, Telemetry, Room, Rule
from app.core.database.schemas import DeviceCreateDTO, DeviceUpdateDTO, DeviceOutDTO, TelemetryDTO, Action, TelemetryOutDTO, RoomCreateDTO, RoomOutDTO, RuleDTO
from app.core.connectivity.mqtt.mqtt_client import MQTTClient
from app.core.EventBus import EventBus, Event, get_event_bus
from app.core.EventHandlers import DeviceTelemetryService
from app.core.connectivity.ui.ui_service import UIService, get_ui_service
from app.core.services.DeviceService import DeviceService, get_device_service
from app.core.services.TelemetryService import TelemetryService, get_telemetry_service
from app.core.services.RoomService import RoomService, get_room_service
from app.core.services.RuleService import RuleService, get_rule_service

load_dotenv()



# FastAPI lifespan - create and destroy resources
@asynccontextmanager
async def lifespan(app: FastAPI):

    loop = asyncio.get_running_loop()
    ui_service = get_ui_service();

    # start event bus and register handlers
    bus = get_event_bus()
    device_telemetry_service = DeviceTelemetryService(loop=loop)
    await bus.subscribe("DeviceConnectedEvent", device_telemetry_service.on_device_connected)
    await bus.subscribe("DeviceTelemetryEvent", device_telemetry_service.on_device_telemetry)

    

    # setup MQTT client
    mqttc = MQTTClient(mqtt.CallbackAPIVersion.VERSION2, client_id="myiot-backend", loop=loop)
    mqttc.setup()
    mqttc.start()
    yield
    # shutdown resources
    mqttc.loop_stop()
    mqttc.disconnect()


app = FastAPI(
    lifespan=lifespan,
    title="MyIoT Platform",
    description="Python FastAPI backend for IoT device management",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

router = APIRouter(prefix="/api")






@router.get("/")
def hello_world():
    return {"message": "OK"}



#######################################################################################################
# Server-sent events (for telemetry streaming to frontend)
# References:
#   https://fastapi.tiangolo.com/tutorial/server-sent-events/#technical-details
#   https://medium.com/@connect.hashblock/real-time-streaming-api-with-fastapi-sse-and-async-event-buffers-building-lightning-fast-data-ad00afb1c0f1
#   https://medium.com/@Rachita_B/lookout-for-these-cryptids-while-working-with-server-sent-events-43afabb3a868

# clients = [] # keep a list of all clients connected to the backend

@router.get("/stream")
async def stream(request: Request):
    """ subscribe to telemetry stream SSEs """
    ui = get_ui_service()
    queue = asyncio.Queue(maxsize=100)
    ui.clients.add(queue) # add a new client

    async def event_stream():
        try:
            while True:
                data = await queue.get()
                yield f"data: {data}\n\n"
        except asyncio.CancelledError:
            ui.clients.remove(queue)
        finally:
            ui.clients.discard(queue)

    return StreamingResponse(event_stream(), media_type="text/event-stream", headers={ "Cache-Control": "no-cache", "X-Accel-Buffering": "no" })


@router.post("/broadcast")
async def broadcast_event(message: str):
    """ Broadcast a test event to add to the SSE stream """
    return await get_ui_service().broadcast_sse(message)
    # message = f"Broadcast {uuid.uuid4()}"
    # for client in get_ui_service().clients:
    #     await client.put(message)
    # return {"status": "broadcasted", "message": message}



#######################################################################################################
# Device CRUD endpoints

@router.post("/devices", response_model=DeviceOutDTO, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreateDTO, db: Session = Depends(get_db)):
    # Check for duplicates
    existing = db.query(Device).filter(
        (Device.name == payload.name) | (Device.device_id == payload.device_id)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400, 
            detail="Device id or name already exists"
        )
    
    device = get_device_service().create(payload)
    if device:
        return device
    else:
        raise HTTPException(
            status_code=500, 
            detail="Unable to create device"
        )


@router.get("/devices", response_model=list[DeviceOutDTO])
def list_devices(db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.id.asc()).all()


@router.get("/devices/{device_id}", response_model=DeviceOutDTO)
def get_device(device_id: str, db: Session = Depends(get_db)):
    # device = db.get(Device, device_id)  # Fast lookup by primary key
    device = db.query(Device).filter((Device.device_id == device_id)).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.put("/devices/{device_id}", response_model=DeviceOutDTO)
def update_device(device_id: str, payload: DeviceUpdateDTO, db: Session = Depends(get_db)):
    # device = db.get(Device, device_id)
    device = db.query(Device).filter((Device.device_id == device_id)).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Update name if provided
    if payload.name and payload.name != device.name:
        if db.query(Device).filter(Device.name == payload.name).first():
            raise HTTPException(status_code=400, detail="Name already in use")
        device.name = payload.name
    
    db.add(device)        # Mark as modified
    db.commit()         # Execute UPDATE
    db.refresh(device)    # Reload from DB
    return device


@router.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: str, db: Session = Depends(get_db)):
    # device = db.get(Device, device_id)
    device = db.query(Device).filter((Device.device_id == device_id)).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    db.delete(device)     # Mark for deletion
    db.commit()         # Execute DELETE
    return None         # 204 responses have no body



#######################################################################################################
# Telemetry CRUD endpoints

@router.get("/telemetry", response_model=list[TelemetryOutDTO])
def list_devices(
                device_id: str | None = None,
                start: datetime | None = None,
                end: datetime | None = None,
                limit: int = Query(5000, le=20000),
                service: TelemetryService = Depends(get_telemetry_service)
    ):
    return service.query(device_id, start, end, limit)



#######################################################################################################
# Room CRUD endpoints

@router.post("/rooms", response_model=RoomOutDTO, status_code=status.HTTP_201_CREATED)
def create_room(payload: RoomCreateDTO, db: Session = Depends(get_db)):
    # Check for duplicates
    existing = db.query(Room).filter(
        (Room.name == payload.name)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400, 
            detail="Room id or name already exists"
        )
    
    room = get_room_service().create(payload)
    if room:
        return room
    else:
        raise HTTPException(
            status_code=500, 
            detail="Unable to create room"
        )


@router.get("/rooms", response_model=list[RoomOutDTO])
def list_rooms(db: Session = Depends(get_db)):
    return db.query(Room).order_by(Room.id.asc()).all()


@router.get("rooms/{id}", response_model=RoomOutDTO)
def get_device(id: int, db: Session = Depends(get_db)):
    room = db.get(Room, id)  # Fast lookup by primary key
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.delete("/rooms/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(id: int, db: Session = Depends(get_db)):
    room = db.get(Room, id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    db.delete(room)     # Mark for deletion
    db.commit()         # Execute DELETE
    return None         # 204 responses have no body



#######################################################################################################
# Rules CRUD endpoints

@router.post("/rules", response_model=RuleDTO, status_code=status.HTTP_201_CREATED)
def create_rule(payload: RuleDTO, db: Session = Depends(get_db)):
    # Check for duplicates
    existing = db.query(Rule).filter(
        (Rule.name == payload.name)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400, 
            detail="Rule id or name already exists"
        )
    
    rule = get_rule_service().create(payload)
    if rule:
        return rule
    else:
        raise HTTPException(
            status_code=500, 
            detail="Unable to create rule"
        )


@router.get("/rules", response_model=list[RuleDTO])
def list_rules(db: Session = Depends(get_db)):
    return db.query(Rule).order_by(Rule.id.asc()).all()


@router.get("rules/{id}", response_model=RuleDTO)
def get_rule(id: int, db: Session = Depends(get_db)):
    rule = db.get(Rule, id)  # Fast lookup by primary key
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@router.delete("/rules/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(id: int, db: Session = Depends(get_db)):
    rule = db.get(Rule, id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    
    db.delete(rule)     # Mark for deletion
    db.commit()         # Execute DELETE
    return None         # 204 responses have no body



app.include_router(router)
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status, Request, APIRouter
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import paho.mqtt.client as mqtt
from contextlib import asynccontextmanager
import asyncio
import uuid

from app.core.database.database import SessionLocal
from app.core.database.models import Device
from app.core.database.schemas import DeviceCreateDTO, DeviceUpdateDTO, DeviceOutDTO, Telemetry, Action
from app.core.connectivity.mqtt.mqtt_client import MQTTClient

load_dotenv()



# FastAPI lifespan - create and destroy resources
@asynccontextmanager
async def lifespan(app: FastAPI):
    mqttc = MQTTClient(mqtt.CallbackAPIVersion.VERSION2, client_id="myiot-backend")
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


# Dependency: Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.get("/")
def hello_world():
    return {"message": "OK"}



#######################################################################################################
# Server-sent events (for telemetry streaming to frontend)
# References:
#   https://fastapi.tiangolo.com/tutorial/server-sent-events/#technical-details
#   https://medium.com/@connect.hashblock/real-time-streaming-api-with-fastapi-sse-and-async-event-buffers-building-lightning-fast-data-ad00afb1c0f1
#   https://medium.com/@Rachita_B/lookout-for-these-cryptids-while-working-with-server-sent-events-43afabb3a868

clients = [] # keep a list of all clients connected to the backend

@router.get("/stream")
async def stream(request: Request):
    """ subscribe to telemetry stream SSEs """
    queue = asyncio.Queue()
    clients.append(queue) # add a new client

    async def event_stream():
        try:
            while True:
                data = await queue.get()
                yield f"data: {data}\n\n"
        except asyncio.CancelledError:
            clients.remove(queue)

    return StreamingResponse(event_stream(), media_type="text/event-stream", headers={ "Cache-Control": "no-cache", "X-Accel-Buffering": "no" })


@router.post("/broadcast")
async def broadcast_event(message: str):
    """ Broadcast a test event to add to the SSE stream """
    # message = f"Broadcast {uuid.uuid4()}"
    for client in clients:
        await client.put(message)
    return {"status": "broadcasted", "message": message}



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
    
    # Create new device
    device = Device(device_id=payload.device_id, name=payload.name)
    db.add(device)          # Stage for INSERT
    db.commit()             # Execute INSERT
    db.refresh(device)      # Reload from DB (get auto-generated ID)
    return device


@router.get("/devices", response_model=list[DeviceOutDTO])
def list_devices(db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.id.asc()).all()


@router.get("devices/{device_id}", response_model=DeviceOutDTO)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)  # Fast lookup by primary key
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.put("/devices/{device_id}", response_model=DeviceOutDTO)
def update_device(device_id: str, payload: DeviceUpdateDTO, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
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
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    db.delete(device)     # Mark for deletion
    db.commit()         # Execute DELETE
    return None         # 204 responses have no body


app.include_router(router)
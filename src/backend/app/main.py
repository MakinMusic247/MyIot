import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import paho.mqtt.client as mqtt
from contextlib import asynccontextmanager

from app.core.database.database import SessionLocal
from app.core.database.models import Device
from app.core.database.schemas import DeviceCreate, DeviceUpdate, DeviceOut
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
    docs_url="/docs", 
    redoc_url=None
)



# Dependency: Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.get("/")
def hello_world():
    return {"message": "OK"}



@app.post("/devices", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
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


@app.get("/devices", response_model=list[DeviceOut])
def list_devices(db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.id.asc()).all()


@app.get("devices/{device_id}", response_model=DeviceOut)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)  # Fast lookup by primary key
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.put("/devices/{device_id}", response_model=DeviceOut)
def update_device(device_id: str, payload: DeviceUpdate, db: Session = Depends(get_db)):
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


@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    db.delete(device)     # Mark for deletion
    db.commit()         # Execute DELETE
    return None         # 204 responses have no body
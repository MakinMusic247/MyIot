'''
    Object schemas for FastAPI / PostgreSQL
    Reference: https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''

from typing import Optional
from pydantic import BaseModel, EmailStr, Field

class DeviceCreate(BaseModel):
    """Schema for creating a user."""
    name: str = Field(min_length=3, max_length=50)
    device_id: str = Field(min_length=3, max_length=255)

class DeviceUpdate(BaseModel):
    """Schema for updating a user (all fields optional)."""
    name: str | None = Field(default=None, min_length=3, max_length=50)

class DeviceOut(BaseModel):
    """Schema for user responses."""
    id: int
    username: str
    created_at: object
    is_active: bool
    
    class Config:
        from_attributes = True  # Allows creating from SQLAlchemy models
from pydantic import BaseModel, field_serializer
from typing import Optional
from datetime import date, datetime
import uuid
from uuid import UUID

class SessionCreate(BaseModel):
    date: date
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: Optional[int] = None
    category: Optional[str] = None
    notes: Optional[str] = None

class SessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    date: date
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: Optional[int] = None
    category: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @field_serializer("id", "user_id")
    def serialize_uuid(self, value):
        return str(value) 
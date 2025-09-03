from pydantic import BaseModel, field_serializer
from typing import Optional, List
from datetime import date, datetime
import uuid
from uuid import UUID

class JournalEntryCreate(BaseModel):
    session_id: Optional[str] = None
    title: Optional[str] = None
    content: str
    experience_type: Optional[str] = None
    date: date
    tags: Optional[List[str]] = []
    attachments: Optional[List[str]] = []

class JournalEntryResponse(BaseModel):
    id: UUID
    user_id: UUID
    session_id: Optional[UUID] = None
    title: Optional[str] = None
    content: str
    experience_type: Optional[str] = None
    date: date
    tags: Optional[List[str]] = []
    attachments: Optional[List[str]] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @field_serializer("id", "user_id", "session_id")
    def serialize_uuid(self, value):
        return str(value) if value is not None else None 
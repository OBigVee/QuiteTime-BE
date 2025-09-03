import uuid
from sqlalchemy import Column, String, Date, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
from app.core.database import Base

class JournalEntry(Base):
    __tablename__ = "journal_entries"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=True)
    title = Column(String)
    content = Column(String)  # rich text
    experience_type = Column(String)
    date = Column(Date, nullable=False)
    tags = Column(JSON, default=list)  # many-to-many, simplified as JSON for MVP
    attachments = Column(JSON, default=list)
    audio_url = Column(String, nullable=True)  # URL to stored audio file
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) 
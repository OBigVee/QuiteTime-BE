from pydantic import BaseModel
from typing import Optional
from datetime import date

class BibleReadingLogCreate(BaseModel):
    date: date
    book: str
    chapter: int
    verse_start: Optional[int] = None
    verse_end: Optional[int] = None
    plan_name: Optional[str] = None

class BibleReadingLogResponse(BaseModel):
    id: str
    user_id: str
    date: date
    book: str
    chapter: int
    verse_start: Optional[int] = None
    verse_end: Optional[int] = None
    plan_name: Optional[str] = None 
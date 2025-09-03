from pydantic import BaseModel, Field, field_serializer
from typing import Optional, List
from datetime import date, datetime
from uuid import UUID

class GoalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: str  # daily, weekly, monthly, yearly
    target_value: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    target_value: Optional[int] = None
    current_value: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    completed: Optional[bool] = None

class GoalProgressEntry(BaseModel):
    id: str
    amount: int
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}

class GoalResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: Optional[str]
    type: str
    target_value: Optional[int]
    current_value: int
    start_date: Optional[date]
    end_date: Optional[date]
    completed: bool
    created_at: datetime
    updated_at: datetime
    progress_history: Optional[List[GoalProgressEntry]] = []

    model_config = {"from_attributes": True} 
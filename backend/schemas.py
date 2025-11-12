"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Action Item schemas
class ActionItemBase(BaseModel):
    description: str
    owner: Optional[str] = None
    due_hint: Optional[str] = None


class ActionItemCreate(ActionItemBase):
    meeting_id: int


class ActionItemUpdate(BaseModel):
    description: Optional[str] = None
    owner: Optional[str] = None
    due_hint: Optional[str] = None
    is_done: Optional[bool] = None


class ActionItem(ActionItemBase):
    id: int
    meeting_id: int
    is_done: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Meeting schemas
class MeetingCreate(BaseModel):
    title: str
    transcript: str


class MeetingSummaryResponse(BaseModel):
    summary: str
    decisions: List[str]
    action_items: List[ActionItemBase]
    agenda_coverage: Optional[str] = None


class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    transcript: Optional[str] = None


class Meeting(BaseModel):
    id: int
    title: str
    transcript: str
    summary: Optional[str] = None
    decisions: Optional[str] = None
    agenda_coverage: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    action_items: List[ActionItem] = []

    class Config:
        from_attributes = True

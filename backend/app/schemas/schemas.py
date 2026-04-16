"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, time, datetime


# ───── HCP Schemas ─────

class HCPBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    territory: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ───── Material Schemas ─────

class MaterialResponse(BaseModel):
    id: int
    name: str
    type: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ───── Sample Schemas ─────

class SampleResponse(BaseModel):
    id: int
    name: str
    product: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


# ───── Attendee Schemas ─────

class AttendeeCreate(BaseModel):
    attendee_name: str


class AttendeeResponse(BaseModel):
    id: int
    attendee_name: str

    class Config:
        from_attributes = True


# ───── Follow-Up Schemas ─────

class FollowUpCreate(BaseModel):
    action: str
    due_date: Optional[date] = None
    status: str = "Pending"


class FollowUpResponse(BaseModel):
    id: int
    action: str
    due_date: Optional[date] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ───── Interaction Material / Sample Link Schemas ─────

class InteractionMaterialCreate(BaseModel):
    material_id: int


class InteractionSampleCreate(BaseModel):
    sample_id: int
    quantity: int = 1


class InteractionMaterialResponse(BaseModel):
    id: int
    material_id: int
    material: Optional[MaterialResponse] = None

    class Config:
        from_attributes = True


class InteractionSampleResponse(BaseModel):
    id: int
    sample_id: int
    quantity: int
    sample: Optional[SampleResponse] = None

    class Config:
        from_attributes = True


# ───── Interaction Schemas ─────

class InteractionBase(BaseModel):
    hcp_id: int
    interaction_type: str = "Meeting"
    interaction_date: date
    interaction_time: Optional[time] = None
    topics_discussed: Optional[str] = None
    summary: Optional[str] = None
    sentiment: str = "Neutral"
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggestions: Optional[str] = None
    created_via: str = "form"


class InteractionCreate(InteractionBase):
    attendees: Optional[List[AttendeeCreate]] = []
    material_ids: Optional[List[int]] = []
    sample_entries: Optional[List[InteractionSampleCreate]] = []


class InteractionUpdate(BaseModel):
    hcp_id: Optional[int] = None
    interaction_type: Optional[str] = None
    interaction_date: Optional[date] = None
    interaction_time: Optional[time] = None
    topics_discussed: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    ai_suggestions: Optional[str] = None
    attendees: Optional[List[AttendeeCreate]] = None
    material_ids: Optional[List[int]] = None
    sample_entries: Optional[List[InteractionSampleCreate]] = None


class InteractionResponse(InteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    hcp: Optional[HCPResponse] = None
    attendees: List[AttendeeResponse] = []
    materials: List[InteractionMaterialResponse] = []
    samples: List[InteractionSampleResponse] = []
    follow_ups: List[FollowUpResponse] = []

    class Config:
        from_attributes = True


# ───── Chat Schemas ─────

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    tool_calls: Optional[List[dict]] = None
    interaction_data: Optional[dict] = None

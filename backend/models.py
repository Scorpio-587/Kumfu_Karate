"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel
from typing import Optional


class ChatMessage(BaseModel):
    """Incoming chat message from student."""
    message: str
    user_email: Optional[str] = None
    user_name: Optional[str] = None


class ChatResponse(BaseModel):
    """Bot response."""
    reply: str
    intent: Optional[str] = None


class BookingRequest(BaseModel):
    """Room booking request."""
    room: str
    date: str            # "2026-03-01"
    start_time: str      # "14:00"
    end_time: str        # "15:00"
    user_email: str
    user_name: str


class BookingResponse(BaseModel):
    """Booking status response."""
    booking_id: str
    status: str
    message: str

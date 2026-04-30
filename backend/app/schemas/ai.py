from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class AiPlanningRequest(BaseModel):
    """Request payload for AI todo planning."""

    message: str = Field(..., min_length=1, max_length=4000)
    timezone: str = Field(default="+08:00", min_length=3, max_length=6)
    planning_days: int = Field(default=7, ge=1, le=30)
    daily_focus_hours: float = Field(default=3.0, ge=0.5, le=16)
    availability_notes: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("message")
    @classmethod
    def normalize_message(cls, value: str) -> str:
        clean = (value or "").strip()
        if not clean:
            raise ValueError("Message cannot be empty")
        return clean

    @field_validator("timezone")
    @classmethod
    def normalize_timezone(cls, value: str) -> str:
        clean = (value or "").strip()
        return clean or "+08:00"


class AiPlannedSession(BaseModel):
    """A recommended time block for a task."""

    todo_id: Optional[str] = None
    title: str
    date: str
    start_time: str
    end_time: str
    minutes: int = Field(..., ge=15, le=720)
    rationale: str


class AiTaskBreakdown(BaseModel):
    """Per-task planning advice."""

    todo_id: Optional[str] = None
    title: str
    due_date: Optional[datetime] = None
    estimated_total_minutes: int = Field(..., ge=0, le=10080)
    suggested_session_count: int = Field(..., ge=0, le=50)
    priority_reason: str


class AiPlanningResponse(BaseModel):
    """Structured AI plan returned to the client."""

    summary: str
    scheduling_strategy: str
    daily_plan: List[AiPlannedSession] = Field(default_factory=list)
    task_breakdown: List[AiTaskBreakdown] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)

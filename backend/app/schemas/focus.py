from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FocusSessionCreate(BaseModel):
    """Schema for creating focus session."""
    duration_seconds: int = Field(..., ge=1, le=24 * 60 * 60)
    completed_at: Optional[datetime] = None
    todo_id: Optional[str] = None
    subtask_id: Optional[str] = None


class FocusSessionResponse(BaseModel):
    """Schema for focus session response."""
    id: str
    duration_seconds: int
    todo_id: Optional[str] = None
    subtask_id: Optional[str] = None
    completed_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True

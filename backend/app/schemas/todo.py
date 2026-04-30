from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class PriorityEnum(str, Enum):
    """Priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CategoryEnum(str, Enum):
    """Task categories"""
    STUDY = "study"
    WORK = "work"
    LIFE = "life"
    OTHER = "other"


class RepeatType(str, Enum):
    """Repeat types"""
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"


class RepeatConfig(BaseModel):
    """Repeat configuration"""
    type: RepeatType
    weekdays: Optional[List[int]] = None  # 0=Monday, 6=Sunday

    @field_validator('weekdays')
    @classmethod
    def validate_weekdays(cls, v, info):
        """Validate weekdays for weekly repeat"""
        repeat_type = info.data.get('type')
        if repeat_type == RepeatType.WEEKLY or repeat_type == 'weekly':
            if not v or len(v) == 0:
                raise ValueError("Weekly repeat must have at least one weekday selected")
            if not all(0 <= day <= 6 for day in v):
                raise ValueError("Weekdays must be between 0 (Monday) and 6 (Sunday)")
        return v


class TodoBase(BaseModel):
    """Base todo schema"""
    title: str = Field(..., min_length=1, max_length=255)
    notes: Optional[str] = Field(None, max_length=1000)
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None
    priority: PriorityEnum = PriorityEnum.MEDIUM
    category: str = Field(default=CategoryEnum.LIFE.value, min_length=1, max_length=50)
    repeat: Optional[RepeatConfig] = None

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Validate end_time is after due_date"""
        if v and info.data.get('due_date'):
            if v <= info.data['due_date']:
                raise ValueError("End time must be after due date")
        return v

    @field_validator('category')
    @classmethod
    def normalize_category(cls, v):
        """Normalize category text."""
        clean = (v or "").strip()
        if not clean:
            raise ValueError("Category cannot be empty")
        return clean


class TodoCreate(TodoBase):
    """Schema for creating a todo"""
    pass


class TodoUpdate(BaseModel):
    """Schema for updating a todo"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    notes: Optional[str] = Field(None, max_length=1000)
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None
    priority: Optional[PriorityEnum] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    repeat: Optional[RepeatConfig] = None
    completed: Optional[bool] = None

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Validate end_time is after due_date"""
        if v and info.data.get('due_date'):
            if v <= info.data['due_date']:
                raise ValueError("End time must be after due date")
        return v

    @field_validator('category')
    @classmethod
    def normalize_category(cls, v):
        """Normalize category text."""
        if v is None:
            return v

        clean = v.strip()
        if not clean:
            raise ValueError("Category cannot be empty")
        return clean


class TodoResponse(BaseModel):
    """Schema for todo response"""
    id: str
    title: str
    notes: Optional[str] = None
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None
    priority: PriorityEnum
    category: str
    completed: bool
    focus_seconds: int = 0
    created_at: datetime
    completed_at: Optional[datetime] = None
    repeat: Optional[RepeatConfig] = None
    subtasks: List["SubtaskResponse"] = Field(default_factory=list)

    class Config:
        from_attributes = True


class SubtaskBase(BaseModel):
    """Base subtask schema"""
    title: str = Field(..., min_length=1, max_length=255)
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None

    @field_validator('title')
    @classmethod
    def normalize_title(cls, v):
        clean = (v or "").strip()
        if not clean:
            raise ValueError("Subtask title cannot be empty")
        return clean

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Validate end_time is after due_date"""
        if v and info.data.get('due_date'):
            if v <= info.data['due_date']:
                raise ValueError("End time must be after due date")
        return v


class SubtaskCreate(SubtaskBase):
    """Schema for creating a subtask"""
    pass


class SubtaskUpdate(BaseModel):
    """Schema for updating a subtask"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None
    completed: Optional[bool] = None

    @field_validator('title')
    @classmethod
    def normalize_title(cls, v):
        if v is None:
            return v
        clean = v.strip()
        if not clean:
            raise ValueError("Subtask title cannot be empty")
        return clean

    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Validate end_time is after due_date"""
        if v and info.data.get('due_date'):
            if v <= info.data['due_date']:
                raise ValueError("End time must be after due date")
        return v


class SubtaskResponse(BaseModel):
    """Schema for subtask response"""
    id: str
    todo_id: str
    title: str
    due_date: Optional[datetime] = None
    end_time: Optional[datetime] = None
    completed: bool
    focus_seconds: int = 0
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FilterBy(str, Enum):
    """Filter options"""
    ALL = "all"
    TODAY = "today"
    WEEK = "week"
    OVERDUE = "overdue"
    COMPLETED = "completed"


class SortBy(str, Enum):
    """Sort options"""
    DUE_DATE = "dueDate"
    PRIORITY = "priority"
    CREATED_AT = "createdAt"


TodoResponse.model_rebuild()

from sqlalchemy import Column, String, Boolean, DateTime, Enum, JSON, Index, ForeignKey, Integer
from datetime import datetime
from app.core.database import Base
import enum


class PriorityEnum(str, enum.Enum):
    """Priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CategoryEnum(str, enum.Enum):
    """Task categories"""
    STUDY = "study"
    WORK = "work"
    LIFE = "life"
    OTHER = "other"


class Todo(Base):
    """Todo model for database"""
    __tablename__ = "todos"

    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    notes = Column(String(1000), nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    completed = Column(Boolean, default=False)
    priority = Column(Enum(PriorityEnum), default=PriorityEnum.MEDIUM)
    category = Column(String(50), default=CategoryEnum.LIFE.value)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    repeat_config = Column(JSON, nullable=True)
    focus_seconds = Column(Integer, nullable=False, default=0)

    # Indexes for query optimization
    __table_args__ = (
        Index('idx_user_id', 'user_id'),
        Index('idx_due_date', 'due_date'),
        Index('idx_completed', 'completed'),
        Index('idx_priority', 'priority'),
    )


class Subtask(Base):
    """Subtask model for database"""
    __tablename__ = "subtasks"

    id = Column(String(50), primary_key=True)
    todo_id = Column(String(50), ForeignKey("todos.id"), nullable=False)
    title = Column(String(255), nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    focus_seconds = Column(Integer, nullable=False, default=0)

    __table_args__ = (
        Index('idx_subtask_todo_id', 'todo_id'),
        Index('idx_subtask_completed', 'completed'),
    )


class FocusSession(Base):
    """Focus session model for database."""
    __tablename__ = "focus_sessions"

    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    duration_seconds = Column(Integer, nullable=False)
    todo_id = Column(String(50), ForeignKey("todos.id"), nullable=True)
    subtask_id = Column(String(50), ForeignKey("subtasks.id"), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_focus_user_id', 'user_id'),
        Index('idx_focus_completed_at', 'completed_at'),
        Index('idx_focus_todo_id', 'todo_id'),
        Index('idx_focus_subtask_id', 'subtask_id'),
    )

from datetime import datetime, timedelta
from typing import List
import uuid

from sqlalchemy.orm import Session

from app.models.todo import FocusSession, Todo, Subtask
from app.schemas.focus import FocusSessionCreate


def create_focus_session(db: Session, user_id: str, payload: FocusSessionCreate) -> FocusSession:
    """Create a focus session."""
    db_todo = None
    db_subtask = None

    if payload.todo_id:
        db_todo = db.query(Todo).filter(Todo.id == payload.todo_id, Todo.user_id == user_id).first()
        if not db_todo:
            raise ValueError("Todo not found")

    if payload.subtask_id:
        db_subtask = (
            db.query(Subtask)
            .join(Todo, Subtask.todo_id == Todo.id)
            .filter(Subtask.id == payload.subtask_id, Todo.user_id == user_id)
            .first()
        )
        if not db_subtask:
            raise ValueError("Subtask not found")

    if db_subtask and db_todo and db_subtask.todo_id != db_todo.id:
        raise ValueError("Subtask does not belong to todo")

    session = FocusSession(
        id=str(uuid.uuid4()),
        user_id=user_id,
        duration_seconds=payload.duration_seconds,
        todo_id=payload.todo_id,
        subtask_id=payload.subtask_id,
        completed_at=payload.completed_at or datetime.utcnow(),
        created_at=datetime.utcnow()
    )
    db.add(session)

    if db_todo:
        current = int(getattr(db_todo, "focus_seconds", 0) or 0)
        db_todo.focus_seconds = current + payload.duration_seconds

    if db_subtask:
        current = int(getattr(db_subtask, "focus_seconds", 0) or 0)
        db_subtask.focus_seconds = current + payload.duration_seconds

    db.commit()
    db.refresh(session)
    return session


def list_focus_sessions(db: Session, user_id: str, days: int = 30) -> List[FocusSession]:
    """List focus sessions for recent days."""
    safe_days = max(1, min(days, 365))
    since = datetime.utcnow() - timedelta(days=safe_days)
    return (
        db.query(FocusSession)
        .filter(FocusSession.user_id == user_id, FocusSession.completed_at >= since)
        .order_by(FocusSession.completed_at.asc())
        .all()
    )

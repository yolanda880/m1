from sqlalchemy.orm import Session
from app.models.todo import Todo, Subtask
from app.schemas.todo import TodoCreate, TodoUpdate, SubtaskCreate, SubtaskUpdate
from app.services.filter_service import get_user_now, to_user_time
from datetime import datetime
from typing import List, Optional
import uuid


def _normalize_repeat_config(repeat_data) -> Optional[dict]:
    """Normalize repeat config from Pydantic model or dict to plain JSON-serializable dict."""
    if not repeat_data:
        return None

    if isinstance(repeat_data, dict):
        repeat_type = repeat_data.get("type")
        weekdays = repeat_data.get("weekdays")
    else:
        repeat_type = getattr(repeat_data, "type", None)
        weekdays = getattr(repeat_data, "weekdays", None)

    if hasattr(repeat_type, "value"):
        repeat_type = repeat_type.value

    return {
        "type": repeat_type,
        "weekdays": weekdays
    }


def create_todo(db: Session, user_id: str, todo_data: TodoCreate) -> Todo:
    """Create a new todo"""
    repeat_dict = _normalize_repeat_config(todo_data.repeat)

    # Create todo instance
    db_todo = Todo(
        id=str(uuid.uuid4()),
        user_id=user_id,
        title=todo_data.title,
        notes=todo_data.notes,
        due_date=todo_data.due_date,
        end_time=todo_data.end_time,
        priority=todo_data.priority,
        category=todo_data.category,
        repeat_config=repeat_dict,
        completed=False,
        created_at=datetime.utcnow()
    )

    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def get_todo(db: Session, user_id: str, todo_id: str) -> Optional[Todo]:
    """Get a single todo by ID"""
    return db.query(Todo).filter(Todo.id == todo_id, Todo.user_id == user_id).first()


def get_all_todos(db: Session, user_id: str) -> List[Todo]:
    """Get all todos"""
    return db.query(Todo).filter(Todo.user_id == user_id).all()


def update_todo(db: Session, user_id: str, todo_id: str, updates: TodoUpdate) -> Optional[Todo]:
    """Update a todo"""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return None

    # Update fields
    update_data = updates.model_dump(exclude_unset=True)

    # Handle repeat config
    if 'repeat' in update_data:
        update_data['repeat_config'] = _normalize_repeat_config(update_data['repeat'])
        del update_data['repeat']

    for field, value in update_data.items():
        setattr(db_todo, field, value)

    db.commit()
    db.refresh(db_todo)
    return db_todo


def delete_todo(db: Session, user_id: str, todo_id: str) -> bool:
    """Delete a todo"""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return False

    db.query(Subtask).filter(Subtask.todo_id == todo_id).delete()
    db.delete(db_todo)
    db.commit()
    return True


def toggle_complete(db: Session, user_id: str, todo_id: str, timezone: str = "+00:00") -> Optional[Todo]:
    """Toggle todo completion status"""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return None

    repeat_type = None
    if db_todo.repeat_config and isinstance(db_todo.repeat_config, dict):
        repeat_type = db_todo.repeat_config.get("type")

    if repeat_type in ("daily", "weekly"):
        user_now = get_user_now(timezone)
        completed_today = False
        if db_todo.completed_at:
            completed_local = to_user_time(db_todo.completed_at, timezone)
            completed_today = completed_local.date() == user_now.date()

        if completed_today:
            db_todo.completed = False
            db_todo.completed_at = None
        else:
            db_todo.completed = True
            db_todo.completed_at = datetime.utcnow()
    else:
        db_todo.completed = not db_todo.completed
        db_todo.completed_at = datetime.utcnow() if db_todo.completed else None

    db.commit()
    db.refresh(db_todo)
    return db_todo


def get_subtasks_by_todo_id(db: Session, todo_id: str) -> List[Subtask]:
    """Get all subtasks for a todo."""
    return db.query(Subtask).filter(Subtask.todo_id == todo_id).order_by(Subtask.created_at.asc()).all()


def get_subtask(db: Session, todo_id: str, subtask_id: str) -> Optional[Subtask]:
    """Get a single subtask by todo and subtask ID."""
    return db.query(Subtask).filter(
        Subtask.id == subtask_id,
        Subtask.todo_id == todo_id
    ).first()


def create_subtask(db: Session, user_id: str, todo_id: str, subtask_data: SubtaskCreate) -> Optional[Subtask]:
    """Create a subtask for a todo."""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return None

    db_subtask = Subtask(
        id=str(uuid.uuid4()),
        todo_id=todo_id,
        title=subtask_data.title,
        due_date=subtask_data.due_date,
        end_time=subtask_data.end_time,
        completed=False,
        created_at=datetime.utcnow()
    )
    db.add(db_subtask)
    db.commit()
    db.refresh(db_subtask)
    return db_subtask


def update_subtask(db: Session, user_id: str, todo_id: str, subtask_id: str, updates: SubtaskUpdate) -> Optional[Subtask]:
    """Update a subtask."""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return None

    db_subtask = get_subtask(db, todo_id, subtask_id)
    if not db_subtask:
        return None

    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_subtask, field, value)

    if "completed" in update_data:
        db_subtask.completed_at = datetime.utcnow() if db_subtask.completed else None

    db.commit()
    db.refresh(db_subtask)
    return db_subtask


def toggle_subtask_complete(db: Session, user_id: str, todo_id: str, subtask_id: str) -> Optional[Subtask]:
    """Toggle subtask completion status."""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return None

    db_subtask = get_subtask(db, todo_id, subtask_id)
    if not db_subtask:
        return None

    db_subtask.completed = not db_subtask.completed
    db_subtask.completed_at = datetime.utcnow() if db_subtask.completed else None

    db.commit()
    db.refresh(db_subtask)
    return db_subtask


def delete_subtask(db: Session, user_id: str, todo_id: str, subtask_id: str) -> bool:
    """Delete a subtask."""
    db_todo = get_todo(db, user_id, todo_id)
    if not db_todo:
        return False

    db_subtask = get_subtask(db, todo_id, subtask_id)
    if not db_subtask:
        return False

    db.delete(db_subtask)
    db.commit()
    return True

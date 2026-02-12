from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.todo import (
    TodoCreate, TodoUpdate, TodoResponse, FilterBy, SortBy,
    SubtaskCreate, SubtaskUpdate, SubtaskResponse
)
from app.services import todo_service
from app.services.filter_service import filter_todos, get_effective_completed, search_todos
from app.services.sort_service import sort_todos

router = APIRouter(prefix="/todos", tags=["todos"])


def convert_subtask_response(subtask):
    """Convert Subtask model to response dict"""
    return {
        "id": subtask.id,
        "todo_id": subtask.todo_id,
        "title": subtask.title,
        "due_date": subtask.due_date,
        "end_time": subtask.end_time,
        "completed": subtask.completed,
        "created_at": subtask.created_at,
        "completed_at": subtask.completed_at
    }


def convert_todo_response(todo, db: Session, timezone: str = "+00:00"):
    """Convert Todo model to response dict"""
    # Handle repeat_config conversion
    repeat = None
    if todo.repeat_config:
        # repeat_config is stored as JSON dict in database
        if isinstance(todo.repeat_config, dict):
            repeat = todo.repeat_config
        else:
            # In case it's a string, parse it
            import json
            repeat = json.loads(todo.repeat_config)

    result = {
        "id": todo.id,
        "title": todo.title,
        "notes": todo.notes,
        "due_date": todo.due_date,
        "end_time": todo.end_time,
        "priority": todo.priority,
        "category": todo.category,
        "completed": get_effective_completed(todo, timezone),
        "created_at": todo.created_at,
        "completed_at": todo.completed_at,
        "repeat": repeat,
        "subtasks": [
            convert_subtask_response(subtask)
            for subtask in todo_service.get_subtasks_by_todo_id(db, todo.id)
        ]
    }

    return result


@router.get("", response_model=List[TodoResponse])
def get_todos(
    filter: FilterBy = Query(FilterBy.ALL),
    sort: SortBy = Query(SortBy.CREATED_AT),
    keyword: str = Query(""),
    timezone: str = Query("+00:00"),
    db: Session = Depends(get_db)
):
    """Get all todos with optional filtering and sorting"""
    todos = todo_service.get_all_todos(db)

    # Apply filter
    todos = filter_todos(todos, filter, timezone)

    # Apply search
    todos = search_todos(todos, keyword)

    # Apply sort
    todos = sort_todos(todos, sort)

    return [convert_todo_response(todo, db, timezone) for todo in todos]


@router.post("", response_model=TodoResponse, status_code=201)
def create_todo(
    todo_data: TodoCreate,
    db: Session = Depends(get_db)
):
    """Create a new todo"""
    todo = todo_service.create_todo(db, todo_data)

    return convert_todo_response(todo, db)


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(
    todo_id: str,
    timezone: str = Query("+00:00"),
    db: Session = Depends(get_db)
):
    """Get a single todo by ID"""
    todo = todo_service.get_todo(db, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return convert_todo_response(todo, db, timezone)


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: str,
    updates: TodoUpdate,
    timezone: str = Query("+00:00"),
    db: Session = Depends(get_db)
):
    """Update a todo"""
    todo = todo_service.update_todo(db, todo_id, updates)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return convert_todo_response(todo, db, timezone)


@router.delete("/{todo_id}", status_code=204)
def delete_todo(
    todo_id: str,
    db: Session = Depends(get_db)
):
    """Delete a todo"""
    success = todo_service.delete_todo(db, todo_id)
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    return None


@router.post("/{todo_id}/toggle", response_model=TodoResponse)
def toggle_complete(
    todo_id: str,
    timezone: str = Query("+00:00"),
    db: Session = Depends(get_db)
):
    """Toggle todo completion status"""
    todo = todo_service.toggle_complete(db, todo_id, timezone)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return convert_todo_response(todo, db, timezone)


@router.post("/{todo_id}/subtasks", response_model=SubtaskResponse, status_code=201)
def create_subtask(
    todo_id: str,
    subtask_data: SubtaskCreate,
    db: Session = Depends(get_db)
):
    """Create subtask for a todo"""
    subtask = todo_service.create_subtask(db, todo_id, subtask_data)
    if not subtask:
        raise HTTPException(status_code=404, detail="Todo not found")
    return convert_subtask_response(subtask)


@router.put("/{todo_id}/subtasks/{subtask_id}", response_model=SubtaskResponse)
def update_subtask(
    todo_id: str,
    subtask_id: str,
    updates: SubtaskUpdate,
    db: Session = Depends(get_db)
):
    """Update subtask"""
    subtask = todo_service.update_subtask(db, todo_id, subtask_id, updates)
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")
    return convert_subtask_response(subtask)


@router.post("/{todo_id}/subtasks/{subtask_id}/toggle", response_model=SubtaskResponse)
def toggle_subtask_complete(
    todo_id: str,
    subtask_id: str,
    db: Session = Depends(get_db)
):
    """Toggle subtask completion status"""
    subtask = todo_service.toggle_subtask_complete(db, todo_id, subtask_id)
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")
    return convert_subtask_response(subtask)


@router.delete("/{todo_id}/subtasks/{subtask_id}", status_code=204)
def delete_subtask(
    todo_id: str,
    subtask_id: str,
    db: Session = Depends(get_db)
):
    """Delete subtask"""
    success = todo_service.delete_subtask(db, todo_id, subtask_id)
    if not success:
        raise HTTPException(status_code=404, detail="Subtask not found")
    return None

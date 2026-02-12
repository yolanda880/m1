from typing import List
from app.models.todo import Todo
from app.schemas.todo import SortBy


def get_priority_value(priority: str) -> int:
    """Convert priority to numeric value for sorting"""
    priority_map = {
        'high': 3,
        'medium': 2,
        'low': 1
    }
    return priority_map.get(priority, 0)


def sort_todos(todos: List[Todo], sort_by: SortBy) -> List[Todo]:
    """Sort todos based on sort type"""
    if sort_by == SortBy.DUE_DATE:
        # Sort by due date, None values go to the end
        return sorted(todos, key=lambda x: (x.due_date is None, x.due_date or datetime.max))

    elif sort_by == SortBy.PRIORITY:
        # Sort by priority (high to low), then by due date
        return sorted(todos, key=lambda x: (
            -get_priority_value(x.priority.value if hasattr(x.priority, 'value') else x.priority),
            x.due_date is None,
            x.due_date or datetime.max
        ))

    elif sort_by == SortBy.CREATED_AT:
        # Sort by created_at, newest first
        return sorted(todos, key=lambda x: x.created_at, reverse=True)

    return todos


# Import datetime for sorting
from datetime import datetime

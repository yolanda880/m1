from typing import List
from datetime import datetime, timedelta
from app.models.todo import Todo
from app.schemas.todo import FilterBy

CATEGORY_ALIASES = {
    "study": ("study", "学习"),
    "work": ("work", "工作"),
    "life": ("life", "生活"),
    "other": ("other", "其他"),
}


def _category_search_text(category: str) -> str:
    """Build searchable text for category with multilingual aliases."""
    normalized = (category or "").strip().lower()
    if not normalized:
        return ""

    aliases = CATEGORY_ALIASES.get(normalized)
    if aliases:
        return " ".join(aliases)

    return normalized


def parse_timezone_offset(timezone_str: str) -> timedelta:
    """Parse timezone string like '+08:00' to timedelta"""
    try:
        sign = 1 if timezone_str[0] == '+' else -1
        hours, minutes = map(int, timezone_str[1:].split(':'))
        return timedelta(hours=sign * hours, minutes=sign * minutes)
    except:
        return timedelta(0)


def get_user_now(timezone_str: str) -> datetime:
    """Get current datetime in user's timezone"""
    utc_now = datetime.utcnow()
    tz_offset = parse_timezone_offset(timezone_str)
    return utc_now + tz_offset


def to_user_time(dt: datetime, timezone_str: str) -> datetime:
    """Convert UTC datetime to user's local datetime by timezone offset."""
    if not dt:
        return dt
    return dt + parse_timezone_offset(timezone_str)


def _normalize_weekdays(weekdays) -> List[int]:
    """Normalize weekdays to int list (0=Monday, 6=Sunday)."""
    if not weekdays:
        return []

    normalized = []
    for day in weekdays:
        try:
            day_int = int(day)
        except (TypeError, ValueError):
            continue
        if 0 <= day_int <= 6:
            normalized.append(day_int)
    return normalized


def is_today(due_date: datetime, user_now: datetime, repeat_config: dict) -> bool:
    """Check if a todo is due today"""
    # Handle repeat tasks
    if repeat_config:
        repeat_type = repeat_config.get('type')

        if repeat_type == 'daily':
            # Daily repeat tasks always show in today
            return True

        elif repeat_type == 'weekly':
            # Check if today's weekday is in the selected weekdays
            weekdays = _normalize_weekdays(repeat_config.get('weekdays'))
            today_weekday = user_now.weekday()  # 0=Monday, 6=Sunday
            return today_weekday in weekdays

    if not due_date:
        return False

    # Non-repeat tasks: check if due date is today
    due_date_local = due_date
    return (due_date_local.year == user_now.year and
            due_date_local.month == user_now.month and
            due_date_local.day == user_now.day)


def is_this_week(due_date: datetime, user_now: datetime, repeat_config: dict) -> bool:
    """Check if a todo is due in current week (Monday-Sunday)."""
    # Handle repeat tasks
    if repeat_config:
        repeat_type = repeat_config.get('type')

        if repeat_type == 'daily':
            # Daily repeat tasks always show in this week
            return True

        elif repeat_type == 'weekly':
            # Weekly repeat tasks should appear in "this week" when weekdays are configured.
            weekdays = _normalize_weekdays(repeat_config.get('weekdays'))
            return len(weekdays) > 0

    if not due_date:
        return False

    # Non-repeat tasks: check if due within current week window.
    week_start = user_now - timedelta(days=user_now.weekday())
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
    week_end = week_start + timedelta(days=7)
    return week_start <= due_date < week_end


def is_overdue(due_date: datetime, completed: bool, user_now: datetime, repeat_config: dict) -> bool:
    """Check if a todo is overdue"""
    if not due_date or completed:
        return False

    # Repeat tasks are never overdue (they auto-repeat)
    if repeat_config and repeat_config.get('type') != 'none':
        return False

    # Non-repeat tasks: check if past due
    return due_date < user_now


def get_effective_completed(todo: Todo, timezone: str = "+00:00", user_now: datetime = None) -> bool:
    """
    Compute effective completion status for UI/filtering.
    For daily/weekly recurring todos, completion is only for today's occurrence.
    """
    repeat_type = None
    if todo.repeat_config and isinstance(todo.repeat_config, dict):
        repeat_type = todo.repeat_config.get('type')

    if repeat_type not in ('daily', 'weekly'):
        return bool(todo.completed)

    if not todo.completed_at:
        return False

    local_now = user_now or get_user_now(timezone)
    local_completed_at = to_user_time(todo.completed_at, timezone)
    return local_completed_at.date() == local_now.date()


def filter_todos(todos: List[Todo], filter_by: FilterBy, timezone: str = "+00:00") -> List[Todo]:
    """Filter todos based on filter type"""
    if filter_by == FilterBy.ALL:
        return todos

    user_now = get_user_now(timezone)
    filtered = []

    for todo in todos:
        effective_completed = get_effective_completed(todo, timezone, user_now)

        if filter_by == FilterBy.TODAY:
            if is_today(todo.due_date, user_now, todo.repeat_config):
                filtered.append(todo)

        elif filter_by == FilterBy.WEEK:
            if is_this_week(todo.due_date, user_now, todo.repeat_config):
                filtered.append(todo)

        elif filter_by == FilterBy.OVERDUE:
            if is_overdue(todo.due_date, effective_completed, user_now, todo.repeat_config):
                filtered.append(todo)

        elif filter_by == FilterBy.COMPLETED:
            if effective_completed:
                filtered.append(todo)

    return filtered


def search_todos(todos: List[Todo], keyword: str) -> List[Todo]:
    """Search todos by keyword in title and notes (case-insensitive)."""
    normalized_keyword = (keyword or "").strip().lower()
    if not normalized_keyword:
        return todos

    return [
        todo for todo in todos
        if normalized_keyword in (todo.title or "").lower()
        or normalized_keyword in (todo.notes or "").lower()
        or normalized_keyword in _category_search_text(todo.category)
    ]

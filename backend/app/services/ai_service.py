import json
from datetime import datetime
from typing import Any, Dict, List

from openai import OpenAI
from sqlalchemy.orm import Session

from app.core.config import settings
from app.schemas.ai import AiPlanningRequest, AiPlanningResponse
from app.services.todo_service import get_all_todos, get_subtasks_by_todo_id


def _serialize_todos(db: Session, user_id: str) -> List[Dict[str, Any]]:
    todos = get_all_todos(db, user_id)
    serialized: List[Dict[str, Any]] = []

    for todo in todos:
        serialized.append(
            {
                "id": todo.id,
                "title": todo.title,
                "notes": todo.notes,
                "due_date": todo.due_date.isoformat() if todo.due_date else None,
                "end_time": todo.end_time.isoformat() if todo.end_time else None,
                "priority": getattr(todo.priority, "value", todo.priority),
                "category": todo.category,
                "completed": todo.completed,
                "focus_seconds": getattr(todo, "focus_seconds", 0),
                "repeat": todo.repeat_config,
                "subtasks": [
                    {
                        "id": subtask.id,
                        "title": subtask.title,
                        "due_date": subtask.due_date.isoformat() if subtask.due_date else None,
                        "end_time": subtask.end_time.isoformat() if subtask.end_time else None,
                        "completed": subtask.completed,
                        "focus_seconds": getattr(subtask, "focus_seconds", 0),
                    }
                    for subtask in get_subtasks_by_todo_id(db, todo.id)
                ],
            }
        )

    return serialized


def _build_input(payload: AiPlanningRequest, todos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    now = datetime.utcnow().isoformat()
    planner_brief = {
        "current_utc_time": now,
        "timezone": payload.timezone,
        "planning_days": payload.planning_days,
        "daily_focus_hours": payload.daily_focus_hours,
        "availability_notes": payload.availability_notes,
        "todos": todos,
    }

    return [
        {
            "role": "system",
            "content": (
                "You are an execution-focused planning assistant for a todo application. "
                "Use the provided todo list and user request to generate a realistic schedule. "
                "Prefer imminent deadlines, split large tasks into multiple sessions, and do not invent todo IDs. "
                "If information is missing, make conservative assumptions and surface them in follow_up_questions. "
                "Return valid JSON only, with keys that match the requested schema exactly. "
                "Use this exact top-level shape: "
                "{"
                "\"summary\": string, "
                "\"scheduling_strategy\": string, "
                "\"daily_plan\": array, "
                "\"task_breakdown\": array, "
                "\"risks\": array, "
                "\"follow_up_questions\": array"
                "}."
            ),
        },
        {
            "role": "user",
            "content": (
                "User request:\n"
                f"{payload.message}\n\n"
                "Application context as JSON:\n"
                f"{json.dumps(planner_brief, ensure_ascii=False)}"
            ),
        },
    ]


def _first_present(data: Dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return default


def _normalize_session(item: Dict[str, Any]) -> Dict[str, Any]:
    start_time = _first_present(item, "start_time", "start", "from", default="")
    end_time = _first_present(item, "end_time", "end", "to", default="")
    minutes = _first_present(item, "minutes", "duration_minutes", "duration", default=30)

    return {
        "todo_id": _first_present(item, "todo_id", "id"),
        "title": _first_present(item, "title", "task", "name", default="未命名任务"),
        "date": _first_present(item, "date", "day", default=datetime.utcnow().strftime("%Y-%m-%d")),
        "start_time": start_time,
        "end_time": end_time,
        "minutes": minutes,
        "rationale": _first_present(item, "rationale", "reason", "note", default="根据任务优先级和截止时间安排。"),
    }


def _normalize_task_breakdown(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "todo_id": _first_present(item, "todo_id", "id"),
        "title": _first_present(item, "title", "task", "name", default="未命名任务"),
        "due_date": _first_present(item, "due_date", "deadline"),
        "estimated_total_minutes": _first_present(
            item,
            "estimated_total_minutes",
            "total_minutes",
            "estimate_minutes",
            default=0,
        ),
        "suggested_session_count": _first_present(
            item,
            "suggested_session_count",
            "session_count",
            "sessions",
            default=0,
        ),
        "priority_reason": _first_present(
            item,
            "priority_reason",
            "reason",
            "priority_note",
            default="根据任务时限和重要性排序。",
        ),
    }


def _normalize_plan_payload(parsed: Dict[str, Any]) -> Dict[str, Any]:
    daily_plan_raw = _first_present(parsed, "daily_plan", "schedule", "plan", default=[])
    task_breakdown_raw = _first_present(parsed, "task_breakdown", "tasks", "task_suggestions", default=[])

    normalized_daily_plan = [
        _normalize_session(item) for item in daily_plan_raw if isinstance(item, dict)
    ]
    normalized_task_breakdown = [
        _normalize_task_breakdown(item) for item in task_breakdown_raw if isinstance(item, dict)
    ]

    summary = _first_present(
        parsed,
        "summary",
        "overview",
        "plan_summary",
        default="已根据你的待办事项生成一份执行计划。",
    )
    strategy = _first_present(
        parsed,
        "scheduling_strategy",
        "strategy",
        "planning_strategy",
        default="优先安排截止时间更近、优先级更高的任务，并尽量拆分为可执行时间块。",
    )

    return {
        "summary": summary,
        "scheduling_strategy": strategy,
        "daily_plan": normalized_daily_plan,
        "task_breakdown": normalized_task_breakdown,
        "risks": _first_present(parsed, "risks", "warnings", default=[]) or [],
        "follow_up_questions": _first_present(
            parsed,
            "follow_up_questions",
            "questions",
            "clarifications",
            default=[],
        ) or [],
    }

def create_plan(db: Session, user_id: str, payload: AiPlanningRequest) -> AiPlanningResponse:
    if not settings.openai_enabled:
        raise RuntimeError("OPENAI_API_KEY is not configured")

    client = OpenAI(
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL,
    )
    todos = _serialize_todos(db, user_id)

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=_build_input(payload, todos),
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("AI provider returned an empty response")

    parsed = json.loads(content)
    normalized = _normalize_plan_payload(parsed)
    return AiPlanningResponse.model_validate(normalized)

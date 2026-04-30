from typing import List

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.focus import FocusSessionCreate, FocusSessionResponse
from app.services import focus_service

router = APIRouter(prefix="/focus", tags=["focus"])


@router.get("/sessions", response_model=List[FocusSessionResponse])
def get_focus_sessions(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get recent focus sessions."""
    return focus_service.list_focus_sessions(db, current_user.id, days)


@router.post("/sessions", response_model=FocusSessionResponse, status_code=201)
def create_focus_session(
    payload: FocusSessionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Create focus session."""
    try:
        return focus_service.create_focus_session(db, current_user.id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

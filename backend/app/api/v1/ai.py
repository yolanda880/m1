from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.ai import AiPlanningRequest, AiPlanningResponse
from app.services import ai_service


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/plan", response_model=AiPlanningResponse)
def plan_todos(
    payload: AiPlanningRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        return ai_service.create_plan(db, current_user.id, payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI planning failed: {exc}") from exc

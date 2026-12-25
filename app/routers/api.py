from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services import habit_service, stats_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/toggle/{habit_id}")
def toggle_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    result = habit_service.toggle_habit_today(db, habit_id, user.id)
    if result is None:
        return {"error": "Habit not found"}

    streak = habit_service.calculate_streak(db, habit_id)
    return {"is_completed": result, "streak": streak}


@router.get("/stats/{habit_id}")
def get_habit_stats(
    habit_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    stats = stats_service.get_habit_stats(db, habit_id)
    if not stats:
        return {"error": "Habit not found"}
    return stats


@router.get("/user-stats")
def get_user_stats(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return stats_service.get_user_overall_stats(db, user.id)
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.models.habit import Habit
from app.models.log import HabitLog


def get_habit_stats(db: Session, habit_id: int, days: int = 30) -> dict:
    habit = db.query(Habit).filter(Habit.id == habit_id).first()
    if not habit:
        return None

    start_date = date.today() - timedelta(days=days)

    logs = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.date >= start_date
    ).all()

    completed_count = sum(1 for log in logs if log.is_completed)
    completion_rate = (completed_count / days * 100) if days > 0 else 0

    return {
        "habit_name": habit.name,
        "period_days": days,
        "completed_days": completed_count,
        "total_days": days,
        "completion_rate": round(completion_rate, 2)
    }


def get_user_overall_stats(db: Session, user_id: int) -> dict:
    habits = db.query(Habit).filter(Habit.user_id == user_id).all()

    total_habits = len(habits)
    active_habits = sum(1 for h in habits if h.status == "active")

    today = date.today()
    completed_today = 0

    for habit in habits:
        log = db.query(HabitLog).filter(
            HabitLog.habit_id == habit.id,
            HabitLog.date == today,
            HabitLog.is_completed == True
        ).first()
        if log:
            completed_today += 1

    return {
        "total_habits": total_habits,
        "active_habits": active_habits,
        "completed_today": completed_today
    }
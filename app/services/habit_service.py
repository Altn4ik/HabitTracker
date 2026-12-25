from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.models.habit import Habit
from app.models.log import HabitLog
from app.schemas.habit import HabitCreate, HabitUpdate


def get_user_habits(db: Session, user_id: int) -> list:
    return db.query(Habit).filter(Habit.user_id == user_id).all()


def get_habit(db: Session, habit_id: int, user_id: int) -> Habit:
    return db.query(Habit).filter(
        Habit.id == habit_id,
        Habit.user_id == user_id
    ).first()


def create_habit(db: Session, user_id: int, habit_data: HabitCreate) -> Habit:
    new_habit = Habit(**habit_data.dict(), user_id=user_id)
    db.add(new_habit)
    db.commit()
    db.refresh(new_habit)
    return new_habit


def update_habit(
    db: Session, habit_id: int, user_id: int, habit_data: HabitUpdate
) -> Habit:
    habit = get_habit(db, habit_id, user_id)
    if not habit:
        return None

    update_data = habit_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(habit, key, value)

    db.commit()
    db.refresh(habit)
    return habit


def delete_habit(db: Session, habit_id: int, user_id: int) -> bool:
    habit = get_habit(db, habit_id, user_id)
    if not habit:
        return False

    db.delete(habit)
    db.commit()
    return True


def toggle_habit_today(db: Session, habit_id: int, user_id: int):
    """Переключает статус выполнения привычки за сегодня"""
    habit = get_habit(db, habit_id, user_id)
    if not habit:
        return None

    today = date.today()
    log = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.date == today
    ).first()

    if log:
        log.is_completed = not log.is_completed
    else:
        log = HabitLog(habit_id=habit_id, date=today, is_completed=True)
        db.add(log)

    db.commit()
    return log.is_completed


def calculate_streak(db: Session, habit_id: int) -> int:
    logs = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.is_completed == True
    ).order_by(HabitLog.date.desc()).all()

    streak = 0
    current_date = date.today()

    for log in logs:
        if log.date == current_date:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break

    return streak
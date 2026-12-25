from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.habit import HabitCreate, HabitUpdate
from app.services import habit_service
from app.dependencies import get_current_user
from app.exceptions import NotFoundError

router = APIRouter(prefix="/habits", tags=["habits"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def list_habits(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    habits = habit_service.get_user_habits(db, user.id)
    return templates.TemplateResponse("habits.html", {
        "request": request,
        "habits": habits,
        "user": user
    })


@router.get("/new", response_class=HTMLResponse)
def create_habit_form(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse("habit_form.html", {
        "request": request,
        "user": user,
        "habit": None
    })


@router.post("/")
def create_habit(
    habit_data: HabitCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    habit = habit_service.create_habit(db, user.id, habit_data)
    return {"message": "Habit created", "habit_id": habit.id}


@router.get("/{habit_id}", response_class=HTMLResponse)
def get_habit(
    habit_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    habit = habit_service.get_habit(db, habit_id, user.id)
    if not habit:
        raise NotFoundError("Habit not found")

    streak = habit_service.calculate_streak(db, habit_id)
    stats = habit_service.get_habit_stats(db, habit_id)

    return templates.TemplateResponse("habit_detail.html", {
        "request": request,
        "habit": habit,
        "streak": streak,
        "stats": stats,
        "user": user
    })


@router.get("/{habit_id}/edit", response_class=HTMLResponse)
def edit_habit_form(
    habit_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    habit = habit_service.get_habit(db, habit_id, user.id)
    if not habit:
        raise NotFoundError("Habit not found")

    return templates.TemplateResponse("habit_form.html", {
        "request": request,
        "habit": habit,
        "user": user
    })


@router.put("/{habit_id}")
def update_habit(
    habit_id: int,
    habit_data: HabitUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    habit = habit_service.update_habit(db, habit_id, user.id, habit_data)
    if not habit:
        raise NotFoundError("Habit not found")
    return {"message": "Habit updated"}


@router.delete("/{habit_id}")
def delete_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    success = habit_service.delete_habit(db, habit_id, user.id)
    if not success:
        raise NotFoundError("Habit not found")
    return {"message": "Habit deleted"}
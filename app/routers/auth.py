from fastapi import APIRouter, Depends, Response, HTTPException, Request, Cookie
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.session import Session as SessionModel
from app.schemas.user import UserCreate, UserLogin
from app.services import auth_service
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    auth_service.create_user(db, user_data)
    return {"message": "User registered successfully"}


@router.post("/login")
def login(user_data: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = auth_service.create_session(db, user.id)

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=86400 * 7  # 7 дней
    )
    return {"message": "Logged in successfully"}


@router.get("/logout")
def logout_get(
    request: Request,
    response: Response,
    session_token: str = Cookie(None),
    db: Session = Depends(get_db)
):
    """Обработчик GET-запроса для выхода через ссылку в браузере"""
    from app.models.session import Session as SessionModel
    from fastapi.responses import RedirectResponse

    # Удаляем сессию из БД
    if session_token:
        db.query(SessionModel).filter(SessionModel.session_token == session_token).delete()
        db.commit()

    # Очищаем cookie
    response.delete_cookie("session_token")

    # Перенаправляем на страницу входа
    return RedirectResponse(url="/login", status_code=303)
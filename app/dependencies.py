from fastapi import Depends, Cookie
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.session import Session as SessionModel
from app.exceptions import NotAuthenticatedError, AccessDeniedError


def get_current_user(
    session_token: str = Cookie(None),
    db: Session = Depends(get_db)
) -> User:
    """Получает текущего пользователя по токену сессии из cookie"""
    if not session_token:
        raise NotAuthenticatedError()

    db_session = db.query(SessionModel).filter(
        SessionModel.session_token == session_token
    ).first()

    if not db_session or db_session.expires_at < datetime.utcnow():
        raise NotAuthenticatedError()

    user = db.query(User).filter(User.id == db_session.user_id).first()
    if not user:
        raise NotAuthenticatedError()

    return user


def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise AccessDeniedError()
    return user


def optional_user(
    session_token: str = Cookie(None),
    db: Session = Depends(get_db)
):
    if not session_token:
        return None

    db_session = db.query(SessionModel).filter(
        SessionModel.session_token == session_token
    ).first()

    if not db_session or db_session.expires_at < datetime.utcnow():
        return None

    return db.query(User).filter(User.id == db_session.user_id).first()
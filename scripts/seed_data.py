import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.habit import Habit
from app.models.log import HabitLog
from app.services.auth_service import hash_password
from datetime import date, timedelta


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    #Очистка
    db.query(HabitLog).delete()
    db.query(Habit).delete()
    db.query(User).delete()

    #пользователи
    user1 = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("password123"),
        role="user"
    )
    admin = User(
        username="admin",
        email="admin@example.com",
        hashed_password=hash_password("admin123"),
        role="admin"
    )
    db.add_all([user1, admin])
    db.commit()

    #привычки
    habit1 = Habit(
        name="Пить воду",
        description="2 литра в день",
        frequency="daily",
        user_id=user1.id
    )
    habit2 = Habit(
        name="Чтение",
        description="30 минут",
        frequency="daily",
        user_id=user1.id
    )
    db.add_all([habit1, habit2])
    db.commit()

    #логи
    log1 = HabitLog(habit_id=habit1.id, date=date.today(), is_completed=True)
    log2 = HabitLog(
        habit_id=habit2.id,
        date=date.today() - timedelta(days=1),
        is_completed=False
    )
    db.add_all([log1, log2])
    db.commit()

    print("Test data seeded successfully!")
    db.close()


if __name__ == "__main__":
    seed()
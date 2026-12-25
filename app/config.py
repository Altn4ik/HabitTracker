import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/habit_tracker"
)
SECRET_KEY = os.getenv("SECRET_KEY", "change_me_in_production")
SESSION_DAYS = int(os.getenv("SESSION_DAYS", "7"))
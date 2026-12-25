from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import csv
import io

from app.database import get_db
from app.models.user import User
from app.models.habit import Habit
from app.dependencies import get_current_user

router = APIRouter(prefix="/import", tags=["import"])


@router.post("/csv")
async def import_habits_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    contents = await file.read()
    csv_file = io.StringIO(contents.decode('utf-8'))
    reader = csv.DictReader(csv_file)

    count = 0
    for row in reader:
        if 'name' in row and row['name']:
            new_habit = Habit(
                name=row['name'],
                description=row.get('description', ''),
                frequency=row.get('frequency', 'daily'),
                user_id=user.id
            )
            db.add(new_habit)
            count += 1

    db.commit()
    return {"message": f"Successfully imported {count} habits"}

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Return, Cancellation

router = APIRouter(
    prefix="/api",
    tags=["Returns and Cancellations"]
)


@router.get("/returns/{user_id}")
def get_returns(user_id: int, db: Session = Depends(get_db)):
    return db.query(Return).filter(
        Return.user_id == user_id
    ).all()


@router.get("/cancellations/{user_id}")
def get_cancellations(user_id: int, db: Session = Depends(get_db)):
    return db.query(Cancellation).filter(
        Cancellation.user_id == user_id
    ).all()

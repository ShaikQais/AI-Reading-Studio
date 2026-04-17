from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.favorite_genres is not None:
        user.favorite_genres = payload.favorite_genres.strip()
    if payload.reading_goal_books_per_month is not None:
        user.reading_goal_books_per_month = payload.reading_goal_books_per_month
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

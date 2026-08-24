from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.dependences.auth import get_current_user, require_admin


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user

@router.get("/", response_model=list[UserResponse])
def get_users(
    search: str | None = None,
    is_active: bool | None = None,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    query = db.query(User)

    if search:
        query = query.filter(
            (User.full_name.like(f"%{search}%")) |
            (User.email.like(f"%{search}%"))
        )

    if is_active is not None:
        query = query.filter(
            User.is_active == is_active
        )

    return query.all()


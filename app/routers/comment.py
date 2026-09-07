from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.comment import (
    CommentCreate,
    CommentResponse
)
from app.dependences.auth import get_current_user
from app.services import comment_service


router = APIRouter(
    prefix="/work-items",
    tags=["Comments"]
)


@router.post(
    "/{work_item_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_comment(
    work_item_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return comment_service.create_comment(
        work_item_id=work_item_id,
        data=data,
        db=db,
        current_user=current_user
    )


@router.get(
    "/{work_item_id}/comments",
    response_model=list[CommentResponse]
)
def get_comments(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return comment_service.get_comments(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )
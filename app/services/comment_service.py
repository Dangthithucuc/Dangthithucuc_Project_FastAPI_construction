from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.site import ConstructionSite, SiteMember
from app.models.work_item import WorkItem
from app.models.comment import Comment
from app.schemas.comment import CommentCreate


def get_work_item_with_access(
    work_item_id: int,
    db: Session,
    current_user: User
):
    # 1. Tìm work item
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    # 2. Tìm công trình
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    # 3. Kiểm tra Owner
    is_owner = site.owner_id == current_user.id

    # 4. Kiểm tra Member
    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == work_item.site_id,
        SiteMember.user_id == current_user.id
    ).first()

    # 5. Người ngoài không được truy cập
    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access comments of this work item"
        )

    return work_item


def create_comment(
    work_item_id: int,
    data: CommentCreate,
    db: Session,
    current_user: User
):
    # Kiểm tra work item tồn tại + quyền truy cập
    get_work_item_with_access(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )

    # Tạo comment
    comment = Comment(
        content=data.content,
        work_item_id=work_item_id,
        user_id=current_user.id
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment


def get_comments(
    work_item_id: int,
    db: Session,
    current_user: User
):
    # Kiểm tra work item tồn tại + quyền truy cập
    get_work_item_with_access(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )

    # Lấy comment thuộc work item này
    comments = db.query(Comment).filter(
        Comment.work_item_id == work_item_id
    ).order_by(
        Comment.created_at.desc()
    ).all()

    return comments

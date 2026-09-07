from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.site import ConstructionSite, SiteMember
from app.models.work_item import WorkItem
from app.schemas.work_item import (
    WorkItemCreate,
    WorkItemUpdate,
    WorkItemAssign,
    WorkStatus,
    WorkPriority
)


def check_site_access(
    site_id: int,
    db: Session,
    current_user: User
):
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Construction site not found"
        )

    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this construction site"
        )

    return site


def check_assignee_in_site(
    site: ConstructionSite,
    assignee_id: int,
    db: Session
):
    assignee_is_owner = site.owner_id == assignee_id

    assignee_is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site.id,
        SiteMember.user_id == assignee_id
    ).first()

    if not assignee_is_owner and not assignee_is_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignee must belong to this construction site"
        )


def create_work_item(
    site_id: int,
    data: WorkItemCreate,
    db: Session,
    current_user: User
):
    site = check_site_access(
        site_id=site_id,
        db=db,
        current_user=current_user
    )

    if data.assignee_id == 0:
        data.assignee_id = None

    if data.assignee_id is not None:
        check_assignee_in_site(
            site=site,
            assignee_id=data.assignee_id,
            db=db
        )

    work_item = WorkItem(
        site_id=site_id,
        title=data.title,
        description=data.description,
        priority=data.priority,
        due_date=data.due_date,
        assignee_id=data.assignee_id,
    )

    db.add(work_item)
    db.commit()
    db.refresh(work_item)
    
    return work_item


def get_work_items(
    site_id: int,
    search: str | None,
    work_status: WorkStatus | None,
    priority: WorkPriority | None,
    assignee_id: int | None,
    limit: int,
    offset: int,
    sort_by: str,
    sort_order: str,
    db: Session,
    current_user: User
):
    check_site_access(
        site_id=site_id,
        db=db,
        current_user=current_user
    )

    query = db.query(WorkItem).filter(
        WorkItem.site_id == site_id
    )

    if search:
        query = query.filter(
            WorkItem.title.ilike(f"%{search}%")
        )

    if work_status:
        query = query.filter(
            WorkItem.status == work_status
        )

    if priority:
        query = query.filter(
            WorkItem.priority == priority
        )

    if assignee_id is not None:
        query = query.filter(
            WorkItem.assignee_id == assignee_id
        )

    if sort_by == "created_at":
        sort_column = WorkItem.created_at

    elif sort_by == "due_date":
        sort_column = WorkItem.due_date

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_by must be created_at or due_date"
        )

    if sort_order == "asc":
        query = query.order_by(
            sort_column.asc()
        )

    elif sort_order == "desc":
        query = query.order_by(
            sort_column.desc()
        )

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_order must be asc or desc"
        )

    return query.offset(offset).limit(limit).all()


def get_work_item(
    work_item_id: int,
    db: Session,
    current_user: User
):
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    check_site_access(
        site_id=work_item.site_id,
        db=db,
        current_user=current_user
    )

    return work_item


def update_work_item(
    work_item_id: int,
    data: WorkItemUpdate,
    db: Session,
    current_user: User
):
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    site = check_site_access(
        site_id=work_item.site_id,
        db=db,
        current_user=current_user
    )

    is_owner = site.owner_id == current_user.id
    is_assignee = work_item.assignee_id == current_user.id

    update_data = data.model_dump(
        exclude_unset=True
    )

    # Permission Matrix:
    # Owner: được cập nhật các field
    # Assignee: chỉ được cập nhật status
    if not is_owner:

        if not is_assignee:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the owner or assignee can update this work item"
            )

        allowed_fields = {"status"}

        for field in update_data:
            if field not in allowed_fields:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Assignee can only update the status"
                )

    # Không đổi assignee ở endpoint update
    if "assignee_id" in update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use the assign endpoint to change assignee"
        )

    for field, value in update_data.items():
        setattr(work_item, field, value)

    db.commit()
    db.refresh(work_item)

    return work_item


def delete_work_item(
    work_item_id: int,
    db: Session,
    current_user: User
):
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    is_owner = site.owner_id == current_user.id

    if not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this work item"
        )

    db.delete(work_item)
    db.commit()


def assign_work_item(
    work_item_id: int,
    data: WorkItemAssign,
    db: Session,
    current_user: User
):
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    is_owner = site.owner_id == current_user.id

    if not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can assign work items"
        )

    check_assignee_in_site(
        site=site,
        assignee_id=data.assignee_id,
        db=db
    )

    work_item.assignee_id = data.assignee_id

    db.commit()
    db.refresh(work_item)

    return work_item
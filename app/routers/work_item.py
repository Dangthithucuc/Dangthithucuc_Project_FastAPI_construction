from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.models.site import ConstructionSite, SiteMember
from app.models.work_item import WorkItem
from app.schemas.work_item import (
    WorkItemCreate,
    WorkItemUpdate,
    WorkItemAssign,
    WorkItemResponse,
    WorkStatus,
    WorkPriority
)
from app.dependences.auth import get_current_user

# Router cho các API có dạng:
# /construction-sites/{site_id}/work-items
router = APIRouter(
    prefix="/construction-sites",
    tags=["Work Items"]
)


# Router cho các API có dạng:
# /work-items/{work_item_id}
work_item_router = APIRouter(
    prefix="/work-items",
    tags=["Work Items"]
)


# =========================================================
# CREATE WORK ITEM
# POST /construction-sites/{site_id}/work-items
# =========================================================

@router.post(
    "/{site_id}/work-items",
    response_model=WorkItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_work_item(
    site_id: int,
    data: WorkItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Kiểm tra công trình có tồn tại không
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Construction site not found"
        )

    # 2. Kiểm tra user có phải owner không
    is_owner = site.owner_id == current_user.id

    # 3. Kiểm tra user có phải member không
    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == current_user.id
    ).first()

    # Không phải owner và cũng không phải member
    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to create work items in this construction site"
        )

    # 4. Nếu có assignee thì kiểm tra assignee có thuộc công trình không
    if data.assignee_id is not None:

        assignee_is_owner = site.owner_id == data.assignee_id

        assignee_is_member = db.query(SiteMember).filter(
            SiteMember.site_id == site_id,
            SiteMember.user_id == data.assignee_id
        ).first()

        if not assignee_is_owner and not assignee_is_member:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must belong to this construction site"
            )

    # 5. Tạo work item
    work_item = WorkItem(
        site_id=site_id,
        title=data.title,
        description=data.description,
        priority=data.priority,
        due_date=data.due_date,
        assignee_id=data.assignee_id
    )

    db.add(work_item)
    db.commit()
    db.refresh(work_item)

    return work_item




@router.get(
    "/{site_id}/work-items",
    response_model=list[WorkItemResponse]
)
def get_work_items(
    site_id: int,
    search: str | None = None,
    work_status: WorkStatus | None = Query(
        default=None,
        alias="status"
    ),
    priority: WorkPriority | None = None,
    assignee_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Kiểm tra công trình có tồn tại không
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == site_id
    ).first()

    if not site:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Construction site not found"
        )

    # 2. Kiểm tra quyền
    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view work items in this construction site"
        )

    # 3. Chỉ lấy work item thuộc công trình này
    query = db.query(WorkItem).filter(
        WorkItem.site_id == site_id
    )

    # 4. Search theo title
    if search:
        query = query.filter(
            WorkItem.title.ilike(f"%{search}%")
        )

    # 5. Filter theo status
    if work_status:
        query = query.filter(
            WorkItem.status == work_status
        )

    # 6. Filter theo priority
    if priority:
        query = query.filter(
            WorkItem.priority == priority
        )

    # 7. Filter theo assignee
    if assignee_id is not None:
        query = query.filter(
            WorkItem.assignee_id == assignee_id
        )

    return query.all()
@work_item_router.patch(
    "/{work_item_id}",
    response_model=WorkItemResponse
)
def update_work_item(
    work_item_id: int,
    data: WorkItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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

    # 2. Kiểm tra user có thuộc công trình không
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == work_item.site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this work item"
        )

    # 3. Nếu cập nhật assignee thì kiểm tra assignee thuộc công trình
    if data.assignee_id is not None:

        assignee_is_owner = site.owner_id == data.assignee_id

        assignee_is_member = db.query(SiteMember).filter(
            SiteMember.site_id == work_item.site_id,
            SiteMember.user_id == data.assignee_id
        ).first()

        if not assignee_is_owner and not assignee_is_member:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must belong to this construction site"
            )

    # 4. Chỉ lấy những field thực sự được gửi lên
    update_data = data.model_dump(
        exclude_unset=True
    )

    # 5. Cập nhật từng field
    for field, value in update_data.items():
        setattr(work_item, field, value)

    # 6. Lưu database
    db.commit()
    db.refresh(work_item)

    return work_item

@work_item_router.delete(
    "/{work_item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_work_item(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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

    # 2. Tìm công trình chứa work item
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    # 3. Kiểm tra quyền
    is_owner = site.owner_id == current_user.id

    if not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this work item"
        )

    # 4. Xóa
    db.delete(work_item)
    db.commit()
    
@work_item_router.patch(
    "/{work_item_id}/assign",
    response_model=WorkItemResponse
)
def assign_work_item(
    work_item_id: int,
    data: WorkItemAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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

    # 3. Kiểm tra quyền
    is_owner = site.owner_id == current_user.id

    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == work_item.site_id,
        SiteMember.user_id == current_user.id
    ).first()

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to assign this work item"
        )

    # 4. Kiểm tra người được giao có thuộc công trình không
    assignee_is_owner = site.owner_id == data.assignee_id

    assignee_is_member = db.query(SiteMember).filter(
        SiteMember.site_id == work_item.site_id,
        SiteMember.user_id == data.assignee_id
    ).first()

    if not assignee_is_owner and not assignee_is_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignee must belong to this construction site"
        )

    # 5. Giao việc
    work_item.assignee_id = data.assignee_id

    db.commit()
    db.refresh(work_item)

    return work_item
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.work_item import (
    WorkItemCreate,
    WorkItemUpdate,
    WorkItemAssign,
    WorkItemResponse,
    WorkStatus,
    WorkPriority
)
from app.dependences.auth import get_current_user
from app.services import work_item_service


router = APIRouter(
    prefix="/construction-sites",
    tags=["Work Items"]
)

work_item_router = APIRouter(
    prefix="/work-items",
    tags=["Work Items"]
)


@router.post(
    "/{site_id}/work-items",
    summary="Tạo hạng mục thi công",
    description=(
        "Tạo một hạng mục thi công mới thuộc công trình. "
        "Người dùng phải là thành viên của công trình."
    ),
    response_model=WorkItemResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        403: {
            "description": "Người dùng không có quyền tạo hạng mục"
        },
        404: {
            "description": "Không tìm thấy công trình"
        }
    }
)
def create_work_item(
    site_id: int,
    data: WorkItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return work_item_service.create_work_item(
        site_id=site_id,
        data=data,
        db=db,
        current_user=current_user
    )


@router.get(
    "/{site_id}/work-items",
    summary="Danh sách hạng mục thi công",
    description=(
        "Lấy danh sách các hạng mục thi công thuộc công trình. "
        "Hỗ trợ tìm kiếm theo tiêu đề, lọc theo trạng thái, "
        "độ ưu tiên, người được giao, phân trang và sắp xếp."
    ),
    response_model=list[WorkItemResponse],
    status_code=status.HTTP_200_OK,
    responses={
        403: {
            "description": "Người dùng không thuộc công trình"
        },
        404: {
            "description": "Không tìm thấy công trình"
        }
    }
)
def get_work_items(
    site_id: int,

    search: str | None = Query(
        default=None,
        description="Tìm kiếm hạng mục theo tiêu đề"
    ),

    work_status: WorkStatus | None = Query(
        default=None,
        alias="status",
        description="Lọc theo trạng thái: TODO, IN_PROGRESS hoặc DONE"
    ),

    priority: WorkPriority | None = Query(
        default=None,
        description="Lọc theo độ ưu tiên: LOW, MEDIUM hoặc HIGH"
    ),

    assignee_id: int | None = Query(
        default=None,
        description="Lọc theo ID người được giao"
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Số lượng hạng mục tối đa được trả về"
    ),

    offset: int = Query(
        default=0,
        ge=0,
        description="Số lượng hạng mục bỏ qua trước khi lấy dữ liệu"
    ),

    sort_by: str = Query(
        default="created_at",
        description="Trường dùng để sắp xếp: created_at hoặc due_date"
    ),

    sort_order: str = Query(
        default="desc",
        description="Thứ tự sắp xếp: asc hoặc desc"
    ),

    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return work_item_service.get_work_items(
        site_id=site_id,
        search=search,
        work_status=work_status,
        priority=priority,
        assignee_id=assignee_id,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
        db=db,
        current_user=current_user
    )


@work_item_router.get(
    "/{work_item_id}",
    summary="Chi tiết hạng mục thi công",
    description=(
        "Lấy thông tin chi tiết của một hạng mục thi công. "
        "Người dùng phải thuộc công trình chứa hạng mục."
    ),
    response_model=WorkItemResponse,
    status_code=status.HTTP_200_OK,
    responses={
        403: {
            "description": "Người dùng không có quyền truy cập"
        },
        404: {
            "description": "Không tìm thấy hạng mục thi công"
        }
    }
)
def get_work_item(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return work_item_service.get_work_item(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )


@work_item_router.patch(
    "/{work_item_id}",
    summary="Cập nhật hạng mục thi công",
    description=(
        "Cập nhật một hoặc nhiều trường của hạng mục thi công. "
        "Chỉ các trường được gửi trong request mới được cập nhật."
    ),
    response_model=WorkItemResponse,
    status_code=status.HTTP_200_OK,
    responses={
        403: {
            "description": "Người dùng không có quyền cập nhật"
        },
        404: {
            "description": "Không tìm thấy hạng mục thi công"
        }
    }
)
def update_work_item(
    work_item_id: int,
    data: WorkItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return work_item_service.update_work_item(
        work_item_id=work_item_id,
        data=data,
        db=db,
        current_user=current_user
    )


@work_item_router.delete(
    "/{work_item_id}",
    summary="Xóa hạng mục thi công",
    description=(
        "Xóa một hạng mục thi công. "
        "Người dùng phải có quyền phù hợp trên công trình."
    ),
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        403: {
            "description": "Người dùng không có quyền xóa"
        },
        404: {
            "description": "Không tìm thấy hạng mục thi công"
        }
    }
)
def delete_work_item(
    work_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    work_item_service.delete_work_item(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )


@work_item_router.patch(
    "/{work_item_id}/assign",
    summary="Giao hạng mục thi công",
    description=(
        "Gán hạng mục thi công cho một thành viên thuộc công trình."
    ),
    response_model=WorkItemResponse,
    status_code=status.HTTP_200_OK,
    responses={
        403: {
            "description": "Người dùng không có quyền giao việc"
        },
        404: {
            "description": "Không tìm thấy hạng mục hoặc người được giao"
        }
    }
)
def assign_work_item(
    work_item_id: int,
    data: WorkItemAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return work_item_service.assign_work_item(
        work_item_id=work_item_id,
        data=data,
        db=db,
        current_user=current_user
    )
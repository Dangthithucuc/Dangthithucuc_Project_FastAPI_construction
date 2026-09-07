import os
import uuid

from fastapi import (
    HTTPException,
    status,
    UploadFile
)
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.site import ConstructionSite, SiteMember
from app.models.work_item import WorkItem
from app.models.attachment import Attachment


# Các loại file được phép upload
ALLOWED_FILE_TYPES = {
    "image/jpeg",
    "image/png",
    "application/pdf"
}

# Giới hạn 5MB
MAX_FILE_SIZE = 5 * 1024 * 1024

# Thư mục lưu file
UPLOAD_DIR = "uploads/attachments"


def get_work_item_with_access(
    work_item_id: int,
    db: Session,
    current_user: User
):
    # Tìm work item
    work_item = db.query(WorkItem).filter(
        WorkItem.id == work_item_id
    ).first()

    if not work_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work item not found"
        )

    # Tìm công trình
    site = db.query(ConstructionSite).filter(
        ConstructionSite.id == work_item.site_id
    ).first()

    # Kiểm tra owner
    is_owner = site.owner_id == current_user.id

    # Kiểm tra member
    is_member = db.query(SiteMember).filter(
        SiteMember.site_id == work_item.site_id,
        SiteMember.user_id == current_user.id
    ).first()

    # Người ngoài không được upload
    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to upload attachments"
        )

    return work_item


def upload_attachment(
    work_item_id: int,
    file: UploadFile,
    db: Session,
    current_user: User
):
    # Kiểm tra work item + quyền truy cập
    get_work_item_with_access(
        work_item_id=work_item_id,
        db=db,
        current_user=current_user
    )

    # Kiểm tra loại file
    if file.content_type not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPG, PNG and PDF files are allowed"
        )

    # Đọc nội dung file
    file_content = file.file.read()

    # Kiểm tra kích thước
    file_size = len(file_content)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size must not exceed 5MB"
        )

    # Tạo thư mục nếu chưa có
    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True
    )

    # Tạo tên file mới để tránh trùng
    file_extension = os.path.splitext(
        file.filename
    )[1]

    unique_filename = (
        f"{uuid.uuid4()}{file_extension}"
    )

    # Đường dẫn lưu file
    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )

    # Lưu file xuống máy
    with open(file_path, "wb") as buffer:
        buffer.write(file_content)

    # Lưu thông tin vào database
    attachment = Attachment(
        filename=file.filename,
        file_path=file_path,
        file_type=file.content_type,
        file_size=file_size,
        work_item_id=work_item_id,
        uploaded_by=current_user.id
    )

    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return attachment
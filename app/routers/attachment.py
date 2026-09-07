from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.schemas.attachment import AttachmentResponse
from app.dependences.auth import get_current_user
from app.services import attachment_service

router = APIRouter(
    prefix="/work-items",
    tags=["Attachments"]
)

@router.post("/{work_item_id}/attachments", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
def upload_attachment(
    work_item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return attachment_service.upload_attachment(
        work_item_id=work_item_id,
        file=file,
        db=db,
        current_user=current_user
    )
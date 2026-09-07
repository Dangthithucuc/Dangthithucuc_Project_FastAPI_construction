from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer,primary_key=True,index=True)
    filename = Column(String(255),nullable=False)
    file_path = Column(String(500),nullable=False)
    file_type = Column(String(100),nullable=False)
    file_size = Column(Integer,nullable=False)
    work_item_id = Column(Integer,ForeignKey("work_items.id"),nullable=False)
    uploaded_by = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime,default=datetime.utcnow)
    work_item = relationship("WorkItem",back_populates="attachments")
    uploader = relationship("User",back_populates="attachments")
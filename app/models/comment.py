from datetime import datetime

from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer,primary_key=True,index=True)
    content = Column(Text,nullable=False)
    work_item_id = Column(Integer,ForeignKey("work_items.id"),nullable=False)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime,default=datetime.utcnow)
    work_item = relationship("WorkItem",back_populates="comments")
    user = relationship("User",back_populates="comments")
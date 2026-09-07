from app.db.database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from sqlalchemy.orm import relationship

class WorkItem(Base):
    __tablename__ = "work_items"

    id = Column(Integer, primary_key=True, index=True)

    site_id = Column(Integer,ForeignKey("construction_sites.id"),nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    assignee_id = Column(Integer,ForeignKey("users.id"),nullable=True)
    status = Column(String(30),default="TODO",nullable=False)
    priority = Column(String(20),default="MEDIUM",nullable=False)
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime,default=datetime.now,nullable=False)
    site = relationship("ConstructionSite", back_populates="work_items")
    assignee = relationship("User", back_populates="assigned_work_items")
    attachments = relationship("Attachment",back_populates="work_item",cascade="all, delete-orphan")
    comments = relationship("Comment",back_populates="work_item",cascade="all, delete-orphan")
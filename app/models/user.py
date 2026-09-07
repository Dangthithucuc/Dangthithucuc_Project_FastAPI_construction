from app.db.database import Base
from sqlalchemy import Column, Integer,String,Boolean,DateTime
from datetime import datetime
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(20), default="USER", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime,default=datetime.now,nullable=False)
    owned_sites = relationship("ConstructionSite",back_populates="owner")
    site_members = relationship("SiteMember",back_populates="user")
    assigned_work_items = relationship("WorkItem",back_populates="assignee")
    attachments = relationship("Attachment",back_populates="uploader")
    comments = relationship("Comment",back_populates="user")
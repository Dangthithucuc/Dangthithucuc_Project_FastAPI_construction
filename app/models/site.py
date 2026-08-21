from app.db.database import Base 
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from sqlalchemy.orm import relationship
class ConstructionSite(Base):
    __tablename__ = "construction_sites"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime, default=datetime.now,nullable=False)
    owner = relationship("User",back_populates="owned_sites")
    members = relationship("SiteMember",back_populates="site") 
    work_items = relationship("WorkItem",back_populates="site")

class SiteMember(Base):
    __tablename__ = "site_members"
    site_id = Column(Integer, ForeignKey("construction_sites.id"),primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"),primary_key=True)
    role = Column(String(20),nullable=False)
    joined_at = Column(DateTime, default=datetime.now,nullable=False)
    site = relationship("ConstructionSite", back_populates="members")
    user = relationship("User", back_populates="site_members")
    
    
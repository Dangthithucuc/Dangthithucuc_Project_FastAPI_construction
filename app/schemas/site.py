from pydantic import BaseModel, ConfigDict
from datetime import datetime




class ConstructionSiteBase(BaseModel):
    name: str
    description: str | None = None


class ConstructionSiteCreate(ConstructionSiteBase):
    owner_id: int


class ConstructionSiteUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class ConstructionSiteResponse(ConstructionSiteBase):
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class SiteMemberBase(BaseModel):
    role: str


class SiteMemberCreate(SiteMemberBase):
    site_id: int
    user_id: int


class SiteMemberUpdate(BaseModel):
    role: str | None = None


class SiteMemberResponse(SiteMemberBase):
    site_id: int
    user_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)
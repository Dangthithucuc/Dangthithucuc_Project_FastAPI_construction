from pydantic import BaseModel, ConfigDict,Field
from datetime import datetime


class ConstructionSiteBase(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=255
    )
    description: str | None = None

class ConstructionSiteCreate(ConstructionSiteBase):
    pass


class ConstructionSiteUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )
    description: str | None = None
class ConstructionSiteResponse(ConstructionSiteBase):
    id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SiteMemberBase(BaseModel):
    role: str


class SiteMemberCreate(SiteMemberBase):
   
    user_id: int


class SiteMemberUpdate(BaseModel):
    role: str | None = None


class SiteMemberResponse(SiteMemberBase):
    site_id: int
    user_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)
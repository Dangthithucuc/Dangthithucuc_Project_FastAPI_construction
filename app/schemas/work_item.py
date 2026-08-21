from pydantic import BaseModel, ConfigDict
from datetime import datetime


class WorkItemBase(BaseModel):
    title: str
    description: str | None = None
    status: str
    priority: str
    due_date: datetime | None = None


class WorkItemCreate(WorkItemBase):
    site_id: int
    assignee_id: int | None = None


class WorkItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    assignee_id: int | None = None
    status: str | None = None
    priority: str | None = None
    due_date: datetime | None = None


class WorkItemResponse(WorkItemBase):
    id: int
    site_id: int
    assignee_id: int | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
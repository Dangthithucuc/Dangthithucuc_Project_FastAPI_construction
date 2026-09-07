from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from enum import Enum


class WorkStatus(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class WorkPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class WorkItemBase(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=255
    )

    description: str | None = None

    priority: WorkPriority = WorkPriority.MEDIUM

    due_date: datetime | None = None


class WorkItemCreate(WorkItemBase):
    assignee_id: int | None = None
    


class WorkItemUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    description: str | None = None

    assignee_id: int | None = None

    status: WorkStatus | None = None

    priority: WorkPriority | None = None

    due_date: datetime | None = None


class WorkItemResponse(WorkItemBase):
    id: int

    site_id: int

    assignee_id: int | None = None

    status: WorkStatus

    created_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True
    )
    
class WorkItemAssign(BaseModel):
    assignee_id: int
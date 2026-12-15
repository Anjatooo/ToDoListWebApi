from pydantic import BaseModel, Field
from uuid import UUID
from enum import Enum
from datetime import datetime


class TaskStatusEnum(int, Enum):
    NOT_COMPLETED = 0
    COMPLETED = 1


class TaskCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=200)
    id_category: UUID
    priority: int = Field(0, ge=0, le=2)
    due_date: datetime | None = None


class TaskResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    uuid_category: UUID
    uuid_user: UUID
    status: int
    priority: int
    due_date: datetime | None

    class Config:
        from_attributes = True

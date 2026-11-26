from datetime import date

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Literal["TODO", "IN_PROGRESS", "COMPLETED", "CANCELLED"] = "TODO"
    priority: Literal["LOW", "MEDIUM", "HIGH"] = "MEDIUM"
    due_date: date | None = None


class TaskResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: str | None
    status: str
    priority: str
    due_date: date | None

    model_config = ConfigDict(from_attributes=True)#Allows Pydantic to read data directly from SQLAlchemy model attributes.

class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Literal["TODO", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
    priority: Literal["LOW", "MEDIUM", "HIGH"]
    due_date: date | None = None

class TaskPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Literal["TODO", "IN_PROGRESS", "COMPLETED", "CANCELLED"] | None = None
    priority: Literal["LOW", "MEDIUM", "HIGH"] | None = None
    due_date: date | None = None    
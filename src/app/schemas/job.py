from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class JobResponse(BaseModel):
    id: UUID
    type: str
    status: str
    requested_by: int
    created_at: datetime
    completed_at: datetime | None
    result_url: str | None
    error_message: str | None

    model_config = ConfigDict(from_attributes=True)
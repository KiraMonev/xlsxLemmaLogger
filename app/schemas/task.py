from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

class TaskStatusResponse(BaseModel):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    error: Optional[str] = None

    class Config:
        from_attributes = True

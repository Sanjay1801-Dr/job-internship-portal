from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SavedJobBase(BaseModel):
    job_id: int


class SavedJobCreate(SavedJobBase):
    pass


class SavedJobRead(SavedJobBase):
    id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

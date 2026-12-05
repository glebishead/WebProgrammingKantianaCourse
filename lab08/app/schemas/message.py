from pydantic import BaseModel, Field
from datetime import datetime


class MessageCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    text: str = Field(..., min_length=1, max_length=500)


class MessageResponse(BaseModel):
    id: int
    username: str
    text: str
    created_at: datetime

    class Config:
        from_attributes = True
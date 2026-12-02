from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str
    age: Optional[int] = Field(None, ge=18, le=120)

class UserCreate(UserBase):
    email: EmailStr

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=18, le=120)

class UserResponse(UserBase):
    id: int
    created_at: datetime

    # Современный способ в Pydantic V2
    model_config = ConfigDict(from_attributes=True)
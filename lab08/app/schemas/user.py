from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str

class UserCreate(UserBase):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Пароль минимум 6 символов")
    age: Optional[int] = Field(None, ge=18, le=120)

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=18, le=120)

class UserResponse(UserBase):
    id: int
    created_at: datetime
    # password НЕ включаем в ответ из соображений безопасности!

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
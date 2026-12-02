from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str
    age: Optional[int] = Field(None, ge=18, le=120)

class UserCreate(UserBase):
    """Схема для создания пользователя (все поля обязательны, кроме age)"""
    email: EmailStr  # Переопределяем для строгой валидации email

class UserUpdate(BaseModel):
    """Схема для обновления (все поля опциональны)"""
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=18, le=120)

class UserResponse(UserBase):
    """Схема ответа (включает id и created_at из БД)"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # Позволяет Pydantic читать данные из SQLAlchemy-объекта
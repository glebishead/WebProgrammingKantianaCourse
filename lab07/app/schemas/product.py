from pydantic import BaseModel, Field
from datetime import datetime

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    price: float = Field(..., gt=0, description="Цена должна быть больше 0")
    stock_quantity: int = Field(..., ge=0, description="Остаток не может быть отрицательным")

class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    stock_quantity: int
    created_at: datetime

    class Config:
        from_attributes = True
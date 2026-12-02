from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional
import logging
from datetime import datetime

# ==========================================
# 1. Настройка логирования
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ==========================================
# 2. Модели данных с валидацией
# ==========================================

class OrderCreate(BaseModel):
    item_name: str = Field(..., min_length=3, max_length=100, description="Название товара")
    quantity: int = Field(..., gt=0, description="Количество должно быть больше 0")
    price: float = Field(..., gt=0, description="Цена за единицу должна быть больше 0")
    customer_email: str = Field(..., description="Email покупателя")

    # 1. Валидация формата (уровень поля)
    @field_validator('customer_email')
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError('Некорректный формат email (должен содержать @ и домен)')
        return v.lower()

    # 2. Валидация бизнес-правил (уровень модели, когда нужны несколько полей)
    @model_validator(mode='after')
    def check_business_rules(self) -> 'OrderCreate':
        # Правило 1: Нельзя заказать более 100 единиц за раз
        if self.quantity > 100:
            raise ValueError('Бизнес-правило: нельзя заказать более 100 единиц товара за один раз')
        
        # Правило 2: Минимальная сумма заказа 100 руб.
        total = self.quantity * self.price
        if total < 100:
            raise ValueError(f'Бизнес-правило: минимальная сумма заказа должна быть не менее 100 руб. (Текущая: {total} руб.)')
        
        return self

class OrderResponse(OrderCreate):
    id: int
    total_price: float
    created_at: str

# ==========================================
# 3. Инициализация приложения и "База данных"
# ==========================================

app = FastAPI(
    title="Лабораторная работа №3: Валидация и ошибки",
    description="API с продвинутой валидацией и обработкой ошибок",
    version="1.0.0"
)

fake_orders_db = {}
next_order_id = 1

@app.get("/", tags=["Info"])
def root():
    return {"message": "Lab 3 Validation API is alive. Visit /docs"}
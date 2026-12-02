from fastapi import FastAPI, HTTPException, status, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional
import logging
from datetime import datetime


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Модели данных с валидацией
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

    # 2. Валидация бизнес-правил (уровень модели)
    @model_validator(mode='after')
    def check_business_rules(self) -> 'OrderCreate':
        if self.quantity > 100:
            raise ValueError('Бизнес-правило: нельзя заказать более 100 единиц товара за один раз')
        
        total = self.quantity * self.price
        if total < 100:
            raise ValueError(f'Бизнес-правило: минимальная сумма заказа должна быть не менее 100 руб. (Текущая: {total} руб.)')
        
        return self

class OrderResponse(OrderCreate):
    id: int
    total_price: float
    created_at: str


# Инициализация приложения и "База данных"
app = FastAPI(
    title="Лабораторная работа №3: Валидация и ошибки",
    description="API с продвинутой валидацией и обработкой ошибок",
    version="1.0.0"
)

fake_orders_db = {}
next_order_id = 1



# Глобальные обработчики ошибок
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Обработчик ошибок валидации (422).
    Разделяет ошибки формата и бизнес-правил.
    """
    errors = []
    for error in exc.errors():
        loc = " -> ".join(str(x) for x in error.get("loc", []) if x != "body")
        msg = error.get("msg", "")
        
        # Если это ошибка бизнес-правила (ValueError из @model_validator)
        if "Бизнес-правило" in msg:
            errors.append({
                "type": "business_rule",
                "location": loc,
                "message": msg.replace("Value error, ", "")
            })
        else:
            errors.append({
                "type": "validation_error",
                "location": loc,
                "message": msg
            })
    
    logger.warning(f"Validation error: {errors}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation failed",
            "details": errors
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Обработчик HTTP-исключений (400, 404, 500 и т.д.)"""
    logger.warning(f"HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


# Endpoints
@app.get("/", tags=["Info"])
def root():
    return {"message": "Lab 3 Validation API is alive. Visit /docs"}

@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(order: OrderCreate):
    """Создать новый заказ с валидацией"""
    global next_order_id
    
    total_price = order.quantity * order.price
    
    new_order = {
        "id": next_order_id,
        "item_name": order.item_name,
        "quantity": order.quantity,
        "price": order.price,
        "customer_email": order.customer_email,
        "total_price": total_price,
        "created_at": datetime.now().isoformat()
    }
    
    fake_orders_db[next_order_id] = new_order
    next_order_id += 1
    
    logger.info(f"Order created: id={new_order['id']}, total={total_price}")
    return new_order

@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
def get_orders():
    """Получить список всех заказов"""
    return list(fake_orders_db.values())

@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def get_order(order_id: int):
    """Получить заказ по ID"""
    if order_id not in fake_orders_db:
        logger.warning(f"Order not found: id={order_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Заказ с id={order_id} не найден"
        )
    return fake_orders_db[order_id]
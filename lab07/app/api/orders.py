from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.repositories.product_repository import ProductRepository
from app.repositories.order_repository import OrderRepository
from app.services.order_service import OrderService
from app.schemas.order import OrderCreate, OrderResponse

router = APIRouter(prefix="/orders", tags=["Orders"])

def get_order_service(
    db: Session = Depends(get_db)
) -> OrderService:
    """Внедряем оба репозитория в сервис заказов"""
    return OrderService(
        product_repo=ProductRepository(),
        order_repo=OrderRepository()
    )

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order_in: OrderCreate, service: OrderService = Depends(get_order_service), db: Session = Depends(get_db)):
    """
    Создать заказ. 
    Выполняется в транзакции с блокировкой строк товаров (FOR UPDATE).
    """
    return service.create_order(db=db, order_in=order_in)

@router.get("/", response_model=List[OrderResponse])
def get_orders(skip: int = 0, limit: int = 100, service: OrderService = Depends(get_order_service), db: Session = Depends(get_db)):
    """Получить список всех заказов"""
    return service.get_all_orders(db=db, skip=skip, limit=limit)

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, service: OrderService = Depends(get_order_service), db: Session = Depends(get_db)):
    """Получить заказ по ID"""
    return service.get_order(db=db, order_id=order_id)

@router.get("/{order_id}/with-items", response_model=OrderResponse)
def get_order_with_items(order_id: int, service: OrderService = Depends(get_order_service), db: Session = Depends(get_db)):
    """Получить заказ с позициями (оптимизация N+1 через joinedload)"""
    return service.get_order_with_items(db=db, order_id=order_id)

@router.get("/with-items", response_model=List[OrderResponse])
def get_orders_with_items(skip: int = 0, limit: int = 100, service: OrderService = Depends(get_order_service), db: Session = Depends(get_db)):
    """Получить все заказы с позициями (оптимизация N+1 через joinedload)"""
    return service.get_all_orders_with_items(db=db, skip=skip, limit=limit)
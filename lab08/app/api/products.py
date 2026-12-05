from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.repositories.product_repository import ProductRepository
from app.services.product_service import ProductService
from app.schemas.product import ProductCreate, ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])

def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(repository=ProductRepository())

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product_in: ProductCreate, service: ProductService = Depends(get_product_service), db: Session = Depends(get_db)):
    """Создать новый товар на складе"""
    return service.create_product(db=db, product_in=product_in)

@router.get("/", response_model=List[ProductResponse])
def get_products(skip: int = 0, limit: int = 100, service: ProductService = Depends(get_product_service), db: Session = Depends(get_db)):
    """Получить список всех товаров"""
    return service.get_all_products(db=db, skip=skip, limit=limit)

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, service: ProductService = Depends(get_product_service), db: Session = Depends(get_db)):
    """Получить товар по ID"""
    return service.get_product(db=db, product_id=product_id)
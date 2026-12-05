from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductResponse


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(self, db: Session, product_in: ProductCreate) -> ProductResponse:
        product = self.repository.create(
            db,
            name=product_in.name,
            price=product_in.price,
            stock_quantity=product_in.stock_quantity
        )
        return ProductResponse.model_validate(product)

    def get_product(self, db: Session, product_id: int) -> ProductResponse:
        product = self.repository.get_by_id(db, product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар с id={product_id} не найден"
            )
        return ProductResponse.model_validate(product)

    def get_all_products(self, db: Session, skip: int = 0, limit: int = 100) -> List[ProductResponse]:
        products = self.repository.get_all(db, skip=skip, limit=limit)
        return [ProductResponse.model_validate(p) for p in products]
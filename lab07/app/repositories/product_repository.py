from sqlalchemy.orm import Session
from app.models.product import Product


class ProductRepository:
    """Доступ к данным товаров с блокировками для транзакций."""

    def get_by_id(self, db: Session, product_id: int) -> Product | None:
        return db.query(Product).filter(Product.id == product_id).first()

    def get_by_id_for_update(self, db: Session, product_id: int) -> Product | None:
        """
        Читает товар и БЛОКИРУЕТ строку до конца транзакции.
        На PostgreSQL: SELECT ... FOR UPDATE
        На SQLite: эмулируется через BEGIN IMMEDIATE
        """
        return (
            db.query(Product)
            .filter(Product.id == product_id)
            .with_for_update()
            .first()
        )

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> list[Product]:
        return db.query(Product).offset(skip).limit(limit).all()

    def create(self, db: Session, name: str, price: float, stock_quantity: int) -> Product:
        product = Product(name=name, price=price, stock_quantity=stock_quantity)
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    def decrease_stock(self, db: Session, product: Product, quantity: int) -> Product:
        """Списывает со склада. Вызывается ВНУТРИ транзакции, commit делает сервис."""
        product.stock_quantity -= quantity
        db.flush()  # Отправляем SQL, но НЕ коммитим
        return product

    def increase_stock(self, db: Session, product: Product, quantity: int) -> Product:
        """Возвращает на склад (например, при отмене заказа)."""
        product.stock_quantity += quantity
        db.flush()
        return product
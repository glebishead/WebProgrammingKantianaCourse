from sqlalchemy.orm import Session, joinedload
from app.models.order import Order, OrderItem


class OrderRepository:
    def create(self, db: Session, user_email: str, total_amount: float) -> Order:
        order = Order(user_email=user_email, total_amount=total_amount, status="pending")
        db.add(order)
        db.flush()
        return order

    def add_item(
        self,
        db: Session,
        order: Order,
        product_id: int,
        quantity: int,
        price_at_purchase: float,
    ) -> OrderItem:
        item = OrderItem(
            order_id=order.id,
            product_id=product_id,
            quantity=quantity,
            price_at_purchase=price_at_purchase,
        )
        db.add(item)
        db.flush()
        return item

    def get_by_id(self, db: Session, order_id: int) -> Order | None:
        return db.query(Order).filter(Order.id == order_id).first()

    def get_by_id_with_items(self, db: Session, order_id: int) -> Order | None:
        """
        Получает заказ СРАЗУ с позициями через JOIN (1 запрос вместо 2).
        Решает проблему N+1.
        """
        return (
            db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id == order_id)
            .first()
        )

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> list[Order]:
        return db.query(Order).offset(skip).limit(limit).all()

    def get_all_with_items(self, db: Session, skip: int = 0, limit: int = 100) -> list[Order]:
        """
        Получает ВСЕ заказы СРАЗУ с позициями через JOIN.
        Решает проблему N+1 для списков.
        """
        return (
            db.query(Order)
            .options(joinedload(Order.items))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_status(self, db: Session, order: Order, status: str) -> Order:
        order.status = status
        db.flush()
        return order
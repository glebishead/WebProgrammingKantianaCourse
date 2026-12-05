from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.repositories.product_repository import ProductRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.order import OrderCreate, OrderResponse


class OrderService:
    """
    Сервис заказов с транзакционной логикой.
    Все операции создания заказа атомарны: либо всё успешно, либо всё откатывается.
    """

    def __init__(self, product_repo: ProductRepository, order_repo: OrderRepository):
        self.product_repo = product_repo
        self.order_repo = order_repo

    def create_order(self, db: Session, order_in: OrderCreate) -> OrderResponse:
        """
        Создаёт заказ атомарно:
        1. Блокирует все товары (FOR UPDATE)
        2. Проверяет остатки
        3. Списывает со склада
        4. Создаёт заказ и позиции
        5. Коммитит транзакцию
        
        Если что-то идёт не так — весь заказ откатывается.
        """
        try:
            # === ФАЗА 1: Блокировка и проверка ===
            items_data = []
            total_amount = 0.0

            for item_in in order_in.items:
                # Блокируем строку товара (FOR UPDATE)
                product = self.product_repo.get_by_id_for_update(db, item_in.product_id)
                
                if not product:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Товар с id={item_in.product_id} не найден"
                    )
                
                # Проверяем остаток
                if product.stock_quantity < item_in.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Недостаточно товара '{product.name}'. "
                               f"Остаток: {product.stock_quantity}, запрошено: {item_in.quantity}"
                    )
                
                items_data.append({
                    "product": product,
                    "quantity": item_in.quantity,
                    "price": product.price
                })
                total_amount += product.price * item_in.quantity

            # === ФАЗА 2: Создание заказа ===
            order = self.order_repo.create(db, order_in.user_email, total_amount)

            # === ФАЗА 3: Создание позиций и списание со склада ===
            for item_data in items_data:
                self.order_repo.add_item(
                    db,
                    order=order,
                    product_id=item_data["product"].id,
                    quantity=item_data["quantity"],
                    price_at_purchase=item_data["price"]
                )
                self.product_repo.decrease_stock(db, item_data["product"], item_data["quantity"])

            # === ФАЗА 4: Коммит транзакции ===
            db.commit()
            db.refresh(order)
            
            return OrderResponse.model_validate(order)

        except HTTPException:
            # Если возникла бизнес-ошибка — откатываем транзакцию
            db.rollback()
            raise
        except Exception as e:
            # Если произошла непредвиденная ошибка — тоже откатываем
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Ошибка при создании заказа: {str(e)}"
            )

    def get_order(self, db: Session, order_id: int) -> OrderResponse:
        order = self.order_repo.get_by_id(db, order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Заказ с id={order_id} не найден"
            )
        return OrderResponse.model_validate(order)

    def get_all_orders(self, db: Session, skip: int = 0, limit: int = 100) -> List[OrderResponse]:
        orders = self.order_repo.get_all(db, skip=skip, limit=limit)
        return [OrderResponse.model_validate(o) for o in orders]

    def get_order_with_items(self, db: Session, order_id: int) -> OrderResponse:
        """Получает заказ с позициями через JOIN (оптимизация N+1)"""
        order = self.order_repo.get_by_id_with_items(db, order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Заказ с id={order_id} не найден"
            )
        return OrderResponse.model_validate(order)

    def get_all_orders_with_items(self, db: Session, skip: int = 0, limit: int = 100) -> List[OrderResponse]:
        """Получает все заказы с позициями через JOIN (оптимизация N+1)"""
        orders = self.order_repo.get_all_with_items(db, skip=skip, limit=limit)
        return [OrderResponse.model_validate(o) for o in orders]
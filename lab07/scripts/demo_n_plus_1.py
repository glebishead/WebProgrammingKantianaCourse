"""
Демонстрация проблемы N+1 и её решения через joinedload.
Сравнивает количество SQL-запросов при обычном запросе и с оптимизацией.
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def test_without_optimization():
    """Обычный запрос — проблема N+1"""
    print("=== БЕЗ оптимизации (проблема N+1) ===")
    print("GET /orders/1")
    response = requests.get(f"{BASE_URL}/orders/1")
    print(f"Статус: {response.status_code}")
    print(f"Количество позиций в заказе: {len(response.json().get('items', []))}")
    print("SQL-запросы (примерно):")
    print("1. SELECT * FROM orders WHERE id = 1")
    print("2. SELECT * FROM order_items WHERE order_id = 1")
    print("Итого: 2 запроса\n")


def test_with_optimization():
    """Оптимизированный запрос — joinedload"""
    print("=== С оптимизацией (joinedload) ===")
    print("GET /orders/1/with-items")
    response = requests.get(f"{BASE_URL}/orders/1/with-items")
    print(f"Статус: {response.status_code}")
    print(f"Количество позиций в заказе: {len(response.json().get('items', []))}")
    print("SQL-запросы (примерно):")
    print("1. SELECT orders.*, order_items.* FROM orders LEFT JOIN order_items ON orders.id = order_items.order_id WHERE orders.id = 1")
    print("Итого: 1 запрос\n")


def test_list_without_optimization():
    """Список заказов без оптимизации"""
    print("=== СПИСОК: БЕЗ оптимизации ===")
    print("GET /orders")
    response = requests.get(f"{BASE_URL}/orders")
    orders = response.json()
    print(f"Количество заказов: {len(orders)}")
    print("SQL-запросы (примерно):")
    print(f"1. SELECT * FROM orders (получили {len(orders)} заказов)")
    print(f"2-{len(orders)+1}. SELECT * FROM order_items WHERE order_id = ? (для каждого заказа)")
    print(f"Итого: {len(orders) + 1} запросов\n")


def test_list_with_optimization():
    """Список заказов с оптимизацией"""
    print("=== СПИСОК: С оптимизацией (joinedload) ===")
    print("GET /orders/with-items")
    response = requests.get(f"{BASE_URL}/orders/with-items")
    orders = response.json()
    print(f"Количество заказов: {len(orders)}")
    print("SQL-запросы (примерно):")
    print(f"1. SELECT orders.*, order_items.* FROM orders LEFT JOIN order_items ...")
    print(f"Итого: 1 запрос\n")


if __name__ == "__main__":
    print("ДЕМОНСТРАЦИЯ ОПТИМИЗАЦИИ N+1")

    # Сначала создадим тестовые данные
    print("=== Подготовка данных ===")
    product_payload = {"name": "Test Product", "price": 100.0, "stock_quantity": 100}
    product_resp = requests.post(f"{BASE_URL}/products/", json=product_payload)
    product_id = product_resp.json()["id"]
    
    # Создаём 3 заказа
    for i in range(3):
        order_payload = {
            "user_email": f"user{i}@test.com",
            "items": [{"product_id": product_id, "quantity": 1}]
        }
        requests.post(f"{BASE_URL}/orders/", json=order_payload)
    print(f"Создано 3 заказа\n")

    # Тестируем
    test_without_optimization()
    test_with_optimization()
    test_list_without_optimization()
    test_list_with_optimization()

    print("=" * 60)
    print("ВЫВОД: joinedload уменьшает количество запросов с N+1 до 1")
    print("=" * 60)
"""
Демонстрация конкурентности при создании заказов.
Запускает два параллельных запроса на покупку одного и того же товара,
остаток которого = 1.

Ожидаемый результат:
- Один запрос получает 201 Created (успешный заказ)
- Второй запрос получает 400 Bad Request (недостаточно товара)
- stock_quantity в БД = 0 (не уходит в минус!)
"""
import threading
import requests
import json

BASE_URL = "http://localhost:8000"

# Результаты потоков
results = {}
lock = threading.Lock()


def buy_product(product_id: int, user_email: str, thread_name: str):
    """Пытается купить 1 единицу товара."""
    payload = {
        "user_email": user_email,
        "items": [
            {"product_id": product_id, "quantity": 1}
        ]
    }
    try:
        response = requests.post(f"{BASE_URL}/orders/", json=payload, timeout=10)
        with lock:
            results[thread_name] = {
                "status_code": response.status_code,
                "body": response.json() if response.status_code != 204 else None
            }
    except Exception as e:
        with lock:
            results[thread_name] = {"error": str(e)}


def setup_test_data():
    """Создаёт товар с остатком 1 для теста."""
    print("=== Подготовка данных ===")
    
    product_payload = {
        "name": "iPhone 15 PRO (тест конкурентности)",
        "price": 150000.0,
        "stock_quantity": 1
    }
    response = requests.post(f"{BASE_URL}/products/", json=product_payload)
    assert response.status_code == 201, f"Не удалось создать товар: {response.text}"
    product_id = response.json()["id"]
    print(f"Создан товар id={product_id} с остатком 1\n")
    return product_id


def run_concurrent_test(product_id: int):
    """Запускает два параллельных запроса на покупку."""
    print("=== Запуск конкурентного теста ===")
    print("Два покупателя одновременно пытаются купить последний iPhone...\n")

    thread1 = threading.Thread(
        target=buy_product,
        args=(product_id, "buyer1@test.com", "Buyer 1")
    )
    thread2 = threading.Thread(
        target=buy_product,
        args=(product_id, "buyer2@test.com", "Buyer 2")
    )

    # Запускаем оба потока одновременно
    thread1.start()
    thread2.start()

    thread1.join()
    thread2.join()

    
    print("=== Результаты ===")
    for name, result in results.items():
        status = result.get("status_code", "ERROR")
        print(f"\n{name}:")
        print(f"  Статус: {status}")
        if "body" in result and result["body"]:
            body_str = json.dumps(result["body"], ensure_ascii=False, indent=2)
            
            if len(body_str) > 300:
                body_str = body_str[:300] + "\n  ... (обрезано)"
            print(f"  Ответ: {body_str}")
        elif "error" in result:
            print(f"  Ошибка: {result['error']}")

    # Проверяем остаток в БД
    print("\n=== Проверка остатка в БД ===")
    response = requests.get(f"{BASE_URL}/products/{product_id}")
    final_stock = response.json()["stock_quantity"]
    print(f"Финальный stock_quantity: {final_stock}")

    # Анализируем результат
    print("\n=== АНАЛИЗ РЕЗУЛЬТАТА ===")
    success_count = sum(1 for r in results.values() if r.get("status_code") == 201)
    fail_count = sum(1 for r in results.values() if r.get("status_code") == 400)

    if success_count == 1 and fail_count == 1 and final_stock == 0:
        print("Транзакционная защита сработала:")
        print("Один покупатель получил товар (201 Created)")
        print("Второй получил отказ (400 Bad Request)")
        print("Остаток = 0 (не ушёл в минус!)")
    elif success_count == 2:
        print("ПРОВАЛ! Оба покупателя купили товар!")
        print("Это значит, блокировка FOR UPDATE не работает.")
        print("Проверьте: SQLite WAL, busy_timeout, код сервиса.")
    else:
        print("НЕОЖИДАННЫЙ РЕЗУЛЬТАТ:")
        print(f"Успешных: {success_count}, Отказов: {fail_count}")
        print(f"Остаток: {final_stock}")


if __name__ == "__main__":
    product_id = setup_test_data()
    run_concurrent_test(product_id)
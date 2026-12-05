"""
Анализ медленных запросов через EXPLAIN QUERY PLAN.
Демонстрирует влияние индексов и JOIN на производительность.
"""
import sqlite3
import time
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def explain_query(title, query, params=None):
    """Выводит план выполнения запроса"""
    print(f"\n{'='*70}")
    print(f"ЗАПРОС: {title}")
    print(f"{'='*70}")
    print(f"SQL: {query}")
    print(f"\nПлан выполнения (EXPLAIN QUERY PLAN):")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"EXPLAIN QUERY PLAN {query}", params or ())
    plan = cursor.fetchall()
    
    for row in plan:
        print(f"  {row}")
    
    conn.close()


def measure_query(title, query, params=None, iterations=100):
    """Измеряет среднее время выполнения запроса"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Прогрев
    cursor.execute(query, params or ())
    cursor.fetchall()
    
    # Замер
    start = time.perf_counter()
    for _ in range(iterations):
        cursor.execute(query, params or ())
        cursor.fetchall()
    end = time.perf_counter()
    
    avg_time = (end - start) / iterations * 1000
    print(f"  Среднее время ({iterations} итераций): {avg_time:.4f} мс")
    
    conn.close()
    return avg_time


def setup_test_data():
    """Создаёт тестовые данные для анализа"""
    print("="*70)
    print("ПОДГОТОВКА ТЕСТОВЫХ ДАННЫХ")
    print("="*70)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Создаём товары, если нет
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        print("Создаём тестовые товары...")
        for i in range(100):
            cursor.execute(
                "INSERT INTO products (name, price, stock_quantity) VALUES (?, ?, ?)",
                (f"Product_{i:03d}", 100.0 + i, 50)
            )
    
    # Создаём заказы, если нет
    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        print("Создаём тестовые заказы...")
        for i in range(50):
            cursor.execute(
                "INSERT INTO orders (user_email, status, total_amount) VALUES (?, ?, ?)",
                (f"user{i}@test.com", "completed", 500.0 + i * 10)
            )
            order_id = cursor.lastrowid
            
            # Добавляем позиции
            for j in range(3):
                product_id = (i * 3 + j) % 100 + 1
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES (?, ?, ?, ?)",
                    (order_id, product_id, 2, 100.0 + product_id)
                )
    
    conn.commit()
    conn.close()
    print("Готово.\n")


def main():
    print("="*70)
    print("АНАЛИЗ МЕДЛЕННЫХ ЗАПРОСОВ - ЛР7")
    print("="*70)
    
    setup_test_data()
    
    # 1. Поиск по индексу (email)
    explain_query(
        "Поиск пользователя по email (индекс ix_users_email)",
        "SELECT * FROM users WHERE email = ?",
        ("user0@test.com",)
    )
    
    # 2. Поиск по индексу (name товара)
    explain_query(
        "Поиск товара по имени (индекс ix_products_name)",
        "SELECT * FROM products WHERE name = ?",
        ("Product_050",)
    )
    
    # 3. JOIN заказов с позициями
    explain_query(
        "Заказ с позициями (LEFT JOIN)",
        """SELECT orders.id, orders.user_email, order_items.product_id, order_items.quantity
           FROM orders
           LEFT JOIN order_items ON orders.id = order_items.order_id
           WHERE orders.id = ?""",
        (1,)
    )
    
    # 4. Подзапрос (менее эффективный)
    explain_query(
        "Заказы с количеством позиций (подзапрос)",
        """SELECT orders.id, 
                  (SELECT COUNT(*) FROM order_items WHERE order_id = orders.id) as item_count
           FROM orders
           WHERE orders.id = ?""",
        (1,)
    )
    
    # 5. Агрегация с GROUP BY
    explain_query(
        "Общая сумма заказов по пользователю",
        """SELECT user_email, SUM(total_amount) as total
           FROM orders
           GROUP BY user_email
           ORDER BY total DESC
           LIMIT 10"""
    )
    
        # 6. Замеры времени
    print(f"\n{'='*70}")
    print("ЗАМЕРЫ ВРЕМЕНИ ВЫПОЛНЕНИЯ")
    print(f"{'='*70}")
    
    print("\n1. Поиск по индексу (email):")
    measure_query(
        "Поиск пользователя по email",
        "SELECT * FROM users WHERE email = ?",
        ("user0@test.com",)
    )
    
    print("\n2. Поиск без индекса (bio LIKE):")
    measure_query(
        "Поиск по bio через LIKE",
        "SELECT * FROM users WHERE bio LIKE ?",
        ("%тест%",)
    )
    
    print("\n3. JOIN заказов с позициями:")
    measure_query(
        "JOIN заказов с позициями",
        """SELECT orders.id, order_items.product_id
           FROM orders
           LEFT JOIN order_items ON orders.id = order_items.order_id
           WHERE orders.id = ?""",
        (1,)
    )
    
    print("\n4. Подзапрос для количества позиций:")
    measure_query(
        "Подзапрос для количества позиций",
        """SELECT orders.id,
                  (SELECT COUNT(*) FROM order_items WHERE order_id = orders.id)
           FROM orders
           WHERE orders.id = ?""",
        (1,)
    )
    
    print(f"\n{'='*70}")
    print("ВЫВОДЫ")
    print(f"{'='*70}")
    print("""
        1. Индексы ускоряют поиск по конкретным полям (email, name).
        2. JOIN эффективнее подзапросов для связанных данных.
        3. EXPLAIN QUERY PLAN показывает, использует ли запрос индекс.
        4. Логирование SQL (echo=True) помогает находить медленные запросы.
        """)


if __name__ == "__main__":
    main()
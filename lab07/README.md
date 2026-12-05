# Лабораторная работа №7: Транзакции, конкурентные изменения и индексы

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1

## Цель работы
Реализовать систему управления заказами с транзакционной целостностью, защитой от конкурентных изменений (race condition) через `SELECT FOR UPDATE`, оптимизацией N+1 запросов через `joinedload` и индексами для ускорения поиска.

## Стек технологий
- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **ORM:** SQLAlchemy 2.0.25 + Alembic 1.13.1
- **БД:** SQLite (с WAL-режимом и блокировками)
- **Архитектура:** Handler / Service / Repository

## Что было реализовано

### 1. Модели данных
- **Product** — товар с остатком на складе (`stock_quantity`)
- **Order** — заказ с суммой и статусом
- **OrderItem** — позиция заказа (связь Order ↔ Product)

### 2. Транзакционная защита от race condition
Проблема: два покупателя одновременно покупают последний товар → оба получают заказ, остаток уходит в минус.

Решение: `SELECT ... FOR UPDATE` блокирует строку товара до конца транзакции.

```python
# Блокируем строку товара
product = db.query(Product).filter(Product.id == id).with_for_update().first()

# Проверяем остаток
if product.stock_quantity < quantity:
    raise HTTPException(400, "Недостаточно товара")

# Списываем
product.stock_quantity -= quantity
db.flush()  # SQL отправлен, но не закоммичен

# ... создаём заказ и позиции ...

db.commit()  # Только теперь всё видно другим транзакциям
```

### 3. Оптимизация N+1 через joinedload
Проблема: при получении списка заказов SQLAlchemy делает N+1 запрос (1 на заказы + N на позиции).

Решение: `joinedload` делает JOIN в одном запросе.

```python
# Без оптимизации: N+1 запросов
orders = db.query(Order).all()

# С оптимизацией: 1 запрос
orders = db.query(Order).options(joinedload(Order.items)).all()
```

### 4. Индексы для ускорения поиска
```python
__table_args__ = (
    Index('ix_products_name', 'name'),
)
```

### 5. Миграции БД (Alembic)
Управление схемой через Alembic: создание таблиц `products`, `orders`, `order_items`.

## Структура проекта
```text
lab07/
├── alembic/                 # Миграции БД
├── app/
│   ├── api/
│   │   ├── products.py      # Endpoints для товаров
│   │   └── orders.py        # Endpoints для заказов
│   ├── models/
│   │   ├── product.py       # Модель Product
│   │   └── order.py         # Модели Order, OrderItem
│   ├── repositories/
│   │   ├── product_repository.py  # С методом get_by_id_for_update()
│   │   └── order_repository.py
│   ├── services/
│   │   └── order_service.py       # Транзакционная логика
│   └── schemas/
│       ├── product.py
│       └── order.py
├── scripts/
│   ├── demo_concurrency.py        # Демонстрация race condition
│   └── demo_n_plus_1.py           # Демонстрация оптимизации N+1
└── requirements.txt
```

## Инструкция по запуску

### 1. Применение миграций
```cmd
cd lab07
alembic upgrade head
```

### 2. Локальный запуск
```cmd
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Демонстрация конкурентности
```cmd
python scripts/demo_concurrency.py
```
Запускает два параллельных запроса на покупку последнего товара. Ожидаемый результат: один получает 201, второй — 400, остаток = 0.

### 4. Демонстрация оптимизации N+1
```cmd
python scripts/demo_n_plus_1.py
```
Сравнивает количество SQL-запросов с `joinedload` и без.

### 5. Docker запуск
```cmd
docker compose up --build
```

## Результаты работы

### 1. Swagger UI с endpoints
> **Скриншот 1:** Группы Products и Orders со всеми методами.
> 
> ![Swagger UI](./screenshots/01_swagger_ui.jpg)

### 2. Демонстрация транзакционной защиты
> **Скриншот 2:** Вывод скрипта demo_concurrency.py — один покупатель получил товар, второй отказ.
> 
> ![Конкурентность](./screenshots/02_concurrency_demo.jpg)

### 3. Оптимизация N+1
> **Скриншот 3:** Вывод скрипта demo_n_plus_1.py — сравнение количества запросов.
> 
> ![N+1 оптимизация](./screenshots/03_n_plus_1_optimization.jpg)
> **Скриншот 4:** Вывод скрипта analyze_queries.py — сравнение скорости запросов.
> 
> ![Анализ медленных запросов](./screenshots/04_query_analysis.jpg)

### 4. Миграции Alembic
> **Скриншот 5:** Создание таблиц products, orders, order_items через Alembic.
> 
> ![Миграции](./screenshots/05_alembic_migrations.jpg)

## Выводы
В ходе лабораторной работы:
- Реализована система управления заказами с транзакционной целостностью
- Внедрена защита от race condition через `SELECT FOR UPDATE`
- Оптимизированы N+1 запросы через `joinedload`
- Добавлены индексы для ускорения поиска
- Настроены миграции БД через Alembic
- Проведена демонстрация конкурентности и оптимизации

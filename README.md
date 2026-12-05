Создам глобальный README для всего курса.
# Веб-программирование: Курс лабораторных работ

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб, группа 3МО-1  
**Учебное заведение:** БФУ им. И. Канта  
**Год:** 2026

---

## О курсе

Курс посвящён разработке веб-приложений на Python с использованием FastAPI. В ходе выполнения лабораторных работ изучены ключевые аспекты веб-разработки: от базовой архитектуры до работы в реальном времени.

---

## Структура проекта

```
WebProgrammingKantianaCourse/
├── lab04/          # Архитектура приложения с разделением слоёв
├── lab05/          # Тестирование API
├── lab06/          # Аутентификация и работа с базой данных
├── lab07/          # Транзакции, конкурентные изменения и индексы
├── lab08/          # WebSocket и реальное время
└── README.md       # Этот файл
```

Каждая лабораторная работа — самостоятельный проект с собственной структурой:

```
labXX/
├── alembic/                    # Миграции базы данных (с lab06)
├── app/
│   ├── api/                    # HTTP endpoints (Handlers)
│   ├── core/                   # Конфигурация, безопасность, утилиты
│   ├── db/                     # Подключение к базе данных
│   ├── models/                 # SQLAlchemy модели
│   ├── repositories/           # Слой доступа к данным
│   ├── schemas/                # Pydantic схемы валидации
│   ├── services/               # Бизнес-логика
│   └── main.py                 # Точка входа
├── static/                     # Статические файлы (HTML, CSS, JS)
├── tests/                      # Тесты (с lab05)
├── .env                        # Переменные окружения (не в Git)
├── .env.example                # Шаблон переменных окружения
├── alembic.ini                 # Конфигурация Alembic
├── docker-compose.yml          # Docker Compose
├── Dockerfile                  # Docker образ
├── requirements.txt            # Зависимости Python
└── README.md                   # Документация лабораторной
```

---

## Лабораторные работы

### Лабораторная работа №4: Архитектура приложения с разделением слоёв

**Цель:** Реализовать чистую архитектуру с разделением ответственности на слои.

**Что реализовано:**
- Архитектура Handler / Service / Repository
- Конфигурация через переменные окружения (pydantic-settings)
- Подключение базы данных SQLite через SQLAlchemy ORM
- Dependency Injection через FastAPI Depends
- CRUD операции для сущности User

**Технологии:** FastAPI, SQLAlchemy, Pydantic, SQLite, Docker

**Запуск:**
```cmd
cd lab04
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №5: Тестирование API

**Цель:** Реализовать автоматические тесты для веб-приложения.

**Что реализовано:**
- Unit-тесты для бизнес-логики с использованием моков
- Integration-тесты для API endpoints
- Тесты валидации входных данных (граничные случаи)
- Отчёт о покрытии кода (pytest-cov)
- Паттерн Arrange-Act-Assert

**Технологии:** pytest, httpx, pytest-cov, pytest-mock

**Запуск тестов:**
```cmd
cd lab05
pytest
pytest --cov=app --cov-report=term-missing
```

---

### Лабораторная работа №6: Аутентификация и работа с базой данных

**Цель:** Реализовать систему аутентификации с JWT и хешированием паролей.

**Что реализовано:**
- Хеширование паролей через bcrypt (passlib)
- JWT-токены для аутентификации (python-jose)
- Миграции базы данных через Alembic
- Endpoints `/auth/register` и `/auth/login`
- Передача пароля через form-data (безопасность)

**Технологии:** passlib, bcrypt, python-jose, Alembic

**Запуск:**
```cmd
cd lab06
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №7: Транзакции, конкурентные изменения и индексы

**Цель:** Реализовать систему управления заказами с транзакционной целостностью.

**Что реализовано:**
- Модели Product, Order, OrderItem
- Транзакционная защита от race condition через `SELECT FOR UPDATE`
- Оптимизация N+1 запросов через `joinedload`
- Индексы для ускорения поиска
- Демонстрация конкурентности (скрипт `demo_concurrency.py`)
- Демонстрация оптимизации N+1 (скрипт `demo_n_plus_1.py`)

**Технологии:** SQLAlchemy (транзакции, блокировки), Alembic

**Запуск:**
```cmd
cd lab07
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Демонстрация конкурентности
python scripts/demo_concurrency.py

# Демонстрация оптимизации N+1
python scripts/demo_n_plus_1.py
```

---

### Лабораторная работа №8: WebSocket и реальное время

**Цель:** Реализовать чат в реальном времени с использованием WebSocket.

**Что реализовано:**
- WebSocket endpoint для двусторонней связи
- ConnectionManager для управления подключениями
- Хранение истории сообщений в базе данных
- Мгновенная доставка сообщений всем клиентам (broadcast)
- Защита от XSS (экранирование HTML)
- Автопереподключение при обрыве связи
- HTML-страница чата на Vanilla JavaScript

**Технологии:** WebSocket, FastAPI WebSocket, JavaScript

**Запуск:**
```cmd
cd lab08
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Открыть чат: http://localhost:8000/chat

---

## Общие инструкции

### Подготовка окружения

1. Клонируйте репозиторий:
```cmd
git clone <repository-url>
cd WebProgrammingKantianaCourse
```

2. Создайте виртуальное окружение:
```cmd
python -m venv .venv
.venv\Scripts\activate
```

3. Для каждой лабораторной работы:
```cmd
cd labXX
pip install -r requirements.txt
```

### Работа с переменными окружения

Для каждой лабораторной работы создайте файл `.env` на основе `.env.example`:
```cmd
copy .env.example .env
```

Отредактируйте `.env` при необходимости (например, включите `DEBUG=True`).

### Docker

Для запуска в Docker:
```cmd
cd labXX
docker compose up --build
```

Остановка:
```cmd
docker compose down
```

### База данных

Для применения миграций (lab06, lab07, lab08):
```cmd
alembic upgrade head
```

Создание новой миграции:
```cmd
alembic revision --autogenerate -m "описание изменений"
```

---

## Итоги курса

В ходе курса изучены ключевые аспекты веб-разработки:

1. **Архитектура приложений** — разделение ответственности на слои (Handler, Service, Repository), Dependency Injection.

2. **Тестирование** — unit-тесты с моками, integration-тесты, тесты валидации, покрытие кода.

3. **Безопасность** — хеширование паролей (bcrypt), JWT-аутентификация, защита от XSS, безопасная передача данных.

4. **Базы данных** — SQLAlchemy ORM, миграции (Alembic), транзакции, блокировки (`SELECT FOR UPDATE`), оптимизация запросов (`joinedload`), индексы.

5. **Конкурентность** — защита от race condition, атомарные операции, изоляция транзакций.

6. **Real-time коммуникация** — WebSocket протокол, двусторонняя связь, broadcast сообщений, управление подключениями.

7. **Контейнеризация** — Docker, Docker Compose, изоляция окружения.

8. **Best practices** — конфигурация через переменные окружения, `.gitignore`, разделение кода и данных, документация.

---

## Технологии

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **ORM:** SQLAlchemy 2.0.25
- **Миграции:** Alembic 1.13.1
- **Валидация:** Pydantic, pydantic-settings
- **Тестирование:** pytest, httpx, pytest-cov
- **Безопасность:** passlib, bcrypt, python-jose
- **База данных:** SQLite
- **Контейнеризация:** Docker, Docker Compose
- **Фронтенд:** HTML, CSS, JavaScript (Vanilla)

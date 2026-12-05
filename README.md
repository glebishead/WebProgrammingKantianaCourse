# Веб-программирование: Курс лабораторных работ

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб, группа 3МО-1  
**Учебное заведение:** БФУ им. И. Канта  
**Год:** 2026

---

## О курсе

Курс посвящён разработке веб-приложений на Python с использованием FastAPI. В ходе выполнения 8 лабораторных работ изучены ключевые аспекты веб-разработки: от настройки окружения и создания первого HTTP-сервера до production-ready конфигурации Nginx с HTTPS и защитой от атак.

---

## Структура проекта

```
WebProgrammingKantianaCourse/
├── lab01/          # Настройка окружения и первый HTTP-сервер
├── lab02/          # REST API для CRUD операций
├── lab03/          # Валидация, бизнес-правила и обработка ошибок
├── lab04/          # Архитектура приложения с разделением слоёв
├── lab05/          # Тестирование API
├── lab06/          # Аутентификация и работа с базой данных
├── lab07/          # Транзакции, конкурентные изменения и индексы
├── lab08/          # Nginx reverse proxy и безопасность
└── README.md       # Этот файл
```

Каждая лабораторная работа — самостоятельный проект с собственной структурой:

```
labXX/
├── app/                        # Исходный код приложения
│   ├── api/                    # HTTP endpoints (Handlers, с lab04)
│   ├── core/                   # Конфигурация, безопасность, утилиты
│   ├── db/                     # Подключение к базе данных
│   ├── models/                 # SQLAlchemy модели
│   ├── repositories/           # Слой доступа к данным
│   ├── schemas/                # Pydantic схемы валидации
│   ├── services/               # Бизнес-логика
│   └── main.py                 # Точка входа
├── static/                     # Статические файлы (HTML, CSS, JS, с lab08)
├── tests/                      # Тесты (с lab05)
├── screenshots/                # Скриншоты для отчёта
├── scripts/                    # Демонстрационные скрипты (lab07, lab08)
├── nginx/                      # Конфигурация Nginx и SSL (lab08)
├── alembic/                    # Миграции базы данных (с lab06)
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

### Лабораторная работа №1: Настройка окружения и первый HTTP-сервер

**Цель:** Настроить окружение разработки, создать простой HTTP-сервер на FastAPI, упаковать приложение в Docker.

**Что реализовано:**
- Установка Python, FastAPI, Uvicorn, виртуальное окружение
- Первый HTTP-сервер с endpoints: `/`, `/health`, `/greet/{name}`, `/info`
- Автоматическая документация через Swagger UI (`/docs`)
- Dockerfile для сборки образа
- docker-compose.yml для оркестрации
- Тестирование endpoints через curl

**Технологии:** Python 3.11, FastAPI, Uvicorn, Docker, Docker Compose

**Запуск:**
```cmd
cd lab01
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №2: REST API для CRUD операций

**Цель:** Спроектировать и реализовать REST API для CRUD-операций над сущностью "Пользователь".

**Что реализовано:**
- Полный CRUD: Create, Read, Update, Delete
- Валидация данных через Pydantic
- Корректные HTTP статус-коды (200, 201, 204, 400, 404, 422)
- In-memory хранилище (имитация базы данных)
- OpenAPI спецификация через Swagger UI

**API Endpoints:**
- `GET /users` — список всех пользователей
- `GET /users/{id}` — получить по ID
- `POST /users` — создать (201 Created)
- `PUT /users/{id}` — обновить
- `DELETE /users/{id}` — удалить (204 No Content)

**Технологии:** FastAPI, Pydantic, Uvicorn, Docker

**Запуск:**
```cmd
cd lab02
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №3: Валидация, бизнес-правила и обработка ошибок

**Цель:** Реализовать продвинутую валидацию входных данных, разделение ошибок формата и бизнес-правил, настроить глобальную обработку исключений и логирование.

**Что реализовано:**
- Двухуровневая валидация: формат полей + бизнес-правила
- `field_validator` для проверки формата (email, длина строк, диапазоны чисел)
- `model_validator` для бизнес-правил (минимальная сумма заказа, лимит количества)
- Глобальные обработчики исключений для единообразных JSON-ответов
- Логирование всех ошибок через стандартный модуль `logging`

**Примеры бизнес-правил:**
- Нельзя заказать более 100 единиц товара за раз
- Минимальная сумма заказа: 100 руб.
- Email должен содержать `@` и домен

**Технологии:** FastAPI, Pydantic (field_validator, model_validator), logging

**Запуск:**
```cmd
cd lab03
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №4: Архитектура приложения с разделением слоёв

**Цель:** Реализовать чистую архитектуру с разделением ответственности на слои.

**Что реализовано:**
- Архитектура Handler / Service / Repository
- Конфигурация через переменные окружения (pydantic-settings)
- Подключение базы данных SQLite через SQLAlchemy ORM
- Dependency Injection через FastAPI Depends
- CRUD операции для сущности User

**Слои:**
- **Handler (API Router)** — HTTP endpoints, статус-коды, JSON
- **Service** — бизнес-логика, проверки
- **Repository** — работа с базой данных
- **Models** — SQLAlchemy модели (таблицы БД)
- **Schemas** — Pydantic схемы (валидация HTTP)

**Технологии:** FastAPI, SQLAlchemy, Pydantic, pydantic-settings, SQLite, Docker

**Запуск:**
```cmd
cd lab04
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №5: Тестирование API

**Цель:** Реализовать автоматические тесты для веб-приложения.

**Что реализовано:**
- Unit-тесты для бизнес-логики с использованием моков (pytest-mock)
- Integration-тесты для API endpoints (TestClient)
- Тесты валидации входных данных (граничные случаи)
- Отчёт о покрытии кода (pytest-cov) — 94%
- Паттерн Arrange-Act-Assert

**Структура тестов:**
- `test_user_service.py` — unit-тесты с моками
- `test_users_api.py` — integration-тесты
- `test_validation.py` — тесты валидации

**Технологии:** pytest, httpx, pytest-cov, pytest-mock

**Запуск тестов:**
```cmd
cd lab05
pytest
pytest --cov=app --cov-report=term-missing
```

---

### Лабораторная работа №6: Аутентификация и работа с базой данных

**Цель:** Реализовать систему аутентификации с JWT и хешированием паролей, настроить миграции базы данных и профили пользователей.

**Что реализовано:**
- Хеширование паролей через bcrypt (passlib)
- JWT-токены для аутентификации (python-jose)
- Миграции базы данных через Alembic
- Endpoints `/auth/register` и `/auth/login`
- Передача пароля через form-data (OAuth2PasswordRequestForm) — безопасность
- Расширенный профиль пользователя: phone, bio, avatar_url
- Защищённые endpoints `/users/me` (GET и PUT) для работы с собственным профилем

**Технологии:** passlib, bcrypt, python-jose, Alembic, OAuth2

**Запуск:**
```cmd
cd lab06
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

### Лабораторная работа №7: Транзакции, конкурентные изменения и индексы

**Цель:** Реализовать систему управления заказами с транзакционной целостностью, защитой от конкурентных изменений и оптимизацией запросов.

**Что реализовано:**
- Модели Product, Order, OrderItem
- Транзакционная защита от race condition через `SELECT FOR UPDATE`
- Оптимизация N+1 запросов через `joinedload`
- Индексы для ускорения поиска (`ix_products_name`, `ix_orders_user_email`)
- SQLite WAL-режим и busy_timeout для блокировок
- Демонстрация конкурентности (скрипт `demo_concurrency.py`)
- Демонстрация оптимизации N+1 (скрипт `demo_n_plus_1.py`)
- Анализ медленных запросов через `EXPLAIN QUERY PLAN` (скрипт `analyze_queries.py`)
- Логирование SQL-запросов (`echo=True`)

**Ключевые концепции:**
- Атомарность транзакций (commit/rollback)
- Изоляция через блокировки строк
- Оптимизация запросов через JOIN и индексы
- Анализ планов выполнения запросов

**Технологии:** SQLAlchemy (транзакции, блокировки, joinedload), Alembic, SQLite

**Запуск:**
```cmd
cd lab07
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Демонстрация конкурентности
python scripts/demo_concurrency.py

# Демонстрация оптимизации N+1
python scripts/demo_n_plus_1.py

# Анализ медленных запросов
python scripts/analyze_queries.py
```

---

### Лабораторная работа №8: Nginx reverse proxy и безопасность

**Цель:** Настроить Nginx в качестве reverse proxy, обеспечить HTTPS-соединение, раздать статические файлы, защитить приложение от SQL-инъекций и настроить CORS и Authorization.

**Что реализовано:**
- Nginx reverse proxy с upstream на FastAPI
- HTTPS с self-signed SSL-сертификатами (TLSv1.2/1.3)
- Автоматический редирект HTTP → HTTPS (301)
- Раздача статических файлов через Nginx (try_files)
- Защита от SQL-инъекций через параметризацию SQLAlchemy
- Authorization: защищённые endpoints `/protected/*` с JWT-токенами
- CORS заголовки на уровне Nginx и FastAPI middleware
- Заголовки безопасности: X-Frame-Options, X-Content-Type-Options, X-XSS-Protection, Referrer-Policy
- Скрипт демонстрации защиты от SQL-инъекций (`test_security.py`)
- Скрипт генерации SSL-сертификатов (`generate_certs.py`)

**Технологии:** Nginx, SSL/TLS, Docker Compose, JWT, CORS

**Запуск:**
```cmd
cd lab08
python scripts/generate_certs.py
docker compose up --build
```

Открыть: https://localhost (принять предупреждение о self-signed сертификате)

---

## Общие инструкции

### Подготовка окружения

1. Клонируйте репозиторий:
```cmd
git clone https://github.com/glebishead/WebProgrammingKantianaCourse.git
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

1. **Настройка окружения** — Python, FastAPI, Uvicorn, Docker, виртуальные окружения.

2. **REST API** — проектирование endpoints, HTTP-методы, статус-коды, CRUD-операции, OpenAPI.

3. **Валидация данных** — Pydantic, field_validator, model_validator, обработка ошибок, логирование.

4. **Архитектура приложений** — разделение ответственности на слои (Handler, Service, Repository), Dependency Injection.

5. **Тестирование** — unit-тесты с моками, integration-тесты, тесты валидации, покрытие кода (94%).

6. **Безопасность** — хеширование паролей (bcrypt), JWT-аутентификация, защита от SQL-инъекций, CORS, заголовки безопасности.

7. **Базы данных** — SQLAlchemy ORM, миграции (Alembic), транзакции, блокировки (`SELECT FOR UPDATE`), оптимизация запросов (`joinedload`), индексы.

8. **Конкурентность** — защита от race condition, атомарные операции, изоляция транзакций.

9. **Производительность** — анализ медленных запросов через `EXPLAIN QUERY PLAN`, оптимизация N+1, логирование SQL.

10. **Production-ready конфигурация** — Nginx reverse proxy, HTTPS, раздача статики, SSL-сертификаты.

11. **Контейнеризация** — Docker, Docker Compose, изоляция окружения.

12. **Best practices** — конфигурация через переменные окружения, `.gitignore`, разделение кода и данных, документация.

---

## Технологии

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **ORM:** SQLAlchemy 2.0.25
- **Миграции:** Alembic 1.13.1
- **Валидация:** Pydantic, pydantic-settings
- **Тестирование:** pytest, httpx, pytest-cov, pytest-mock
- **Безопасность:** passlib, bcrypt, python-jose, JWT
- **База данных:** SQLite
- **Proxy:** Nginx 1.31.10
- **Контейнеризация:** Docker, Docker Compose
- **Фронтенд:** HTML, CSS, JavaScript (Vanilla)
- **Протоколы:** HTTP/REST, HTTPS/TLS

# Лабораторная работа №4: Архитектура приложения с разделением слоёв

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1

## Цель работы

Реализовать чистую архитектуру веб-приложения с разделением ответственности на слои: Handler (HTTP), Service (бизнес-логика), Repository (доступ к данным). Настроить конфигурацию через переменные окружения и подключить базу данных через SQLAlchemy ORM.

## Стек технологий

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **ORM:** SQLAlchemy 2.0.25
- **Валидация:** Pydantic, pydantic-settings
- **БД:** SQLite
- **Конфигурация:** python-dotenv
- **Контейнеризация:** Docker, Docker Compose

## Архитектура приложения

```
HTTP-запрос
    ↓
[Handler / Router]  ← HTTP: пути, статус-коды, JSON
    ↓
[Service]           ← Бизнес-правила
    ↓
[Repository]        ← SQL-запросы
    ↓
[База данных]
```

**Принцип:** зависимости направлены только вниз. Handler не знает про SQL, Repository не знает про HTTP.

## Структура проекта

```text
lab04/
├── app/
│   ├── api/              # HTTP endpoints (Handlers)
│   ├── core/             # Конфигурация
│   ├── db/               # Подключение к БД
│   ├── models/           # SQLAlchemy модели
│   ├── schemas/          # Pydantic схемы
│   ├── services/         # Бизнес-логика
│   ├── repositories/     # CRUD операции
│   └── main.py           # Точка входа
├── .env                  # Переменные окружения
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## API Endpoints

| Метод | Путь | Описание | Статус |
|-------|------|----------|--------|
| GET | `/users` | Список пользователей | 200 |
| GET | `/users/{id}` | Получить по ID | 200 |
| POST | `/users` | Создать пользователя | 201 |
| PUT | `/users/{id}` | Обновить данные | 200 |
| DELETE | `/users/{id}` | Удалить пользователя | 204 |

## Инструкция по запуску

### 1. Локальный запуск

```cmd
# Активировать окружение (из корня репозитория)
.venv\Scripts\activate

# Перейти в папку lab04
cd lab04

# Запустить сервер
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Документация доступна по адресу: http://localhost:8000/docs

### 2. Docker запуск

```cmd
cd lab04
docker compose up --build
```

Остановка: `docker compose down`

## Результаты работы

### 1. Структура проекта с разделением слоёв

> **Скриншот 1:** Папки `api/`, `services/`, `repositories/`, `models/`, `schemas/`, `core/`, `db/`.
> 
> ![Структура проекта](./screenshots/01_project_structure.jpg)

### 2. Swagger UI с CRUD методами

> **Скриншот 2:** Интерфейс документации со всеми endpoints.
> 
> ![Swagger UI](./screenshots/02_swagger_ui.jpg)

### 3. Тестирование CRUD операций

> **Скриншот 3:** Успешное выполнение POST (201), GET (200), PUT (200), DELETE (204).
> 
> ![CRUD тесты](./screenshots/03_crud_test.jpg)

### 4. Работа в Docker

> **Скриншот 4:** Работающий контейнер (статус Up).
> 
> ![Docker](./screenshots/04_docker_compose.jpg)

## Выводы

В ходе лабораторной работы:
- Реализована чистая архитектура с разделением на Handler/Service/Repository
- Настроена конфигурация через переменные окружения (`.env`)
- Подключена база данных SQLite через SQLAlchemy ORM
- Реализован Dependency Injection через `Depends` в FastAPI
- Приложение контейнеризировано и протестировано в Docker

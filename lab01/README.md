# Лабораторная работа №1: Настройка окружения и первый HTTP-сервер

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1

## Цель работы

Настроить окружение разработки, создать простой HTTP-сервер на FastAPI, упаковать приложение в Docker и настроить его запуск через `docker-compose.yml`.

## Стек технологий

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **Сервер:** Uvicorn 0.27.0
- **Контейнеризация:** Docker, Docker Compose

## Структура проекта

```
WebProgrammingKantianaCourse/
├── .venv/                    # Единое виртуальное окружение
├── requirements.txt          # Общие зависимости (fastapi, uvicorn)
│
└── lab01/
    ├── app/
    │   ├── __init__.py
    │   └── main.py           # FastAPI приложение
    ├── Dockerfile            # Сборка Docker-образа
    ├── docker-compose.yml    # Оркестрация контейнеров
    ├── requirements.txt      # Зависимости для Docker
    ├── .dockerignore
    └── README.md
```

## API Endpoints

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Приветствие |
| GET | `/health` | Health check |
| GET | `/greet/{name}` | Персонализированное приветствие |
| GET | `/info` | Информация о сервере |
| GET | `/docs` | Swagger UI (автодокументация) |

## Инструкция по запуску

### 1. Локальный запуск

```bash
# Активировать окружение
.venv\Scripts\activate

# Перейти в папку лабораторной
cd lab01

# Запустить сервер
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Проверка: открыть в браузере http://localhost:8000/docs

### 2. Docker

```bash
cd lab01

# Собрать образ
docker build -t lab1-fastapi .

# Запустить контейнер
docker run -d -p 8000:8000 --name lab1_container lab1-fastapi
```

### 3. Docker Compose

```bash
cd lab01
docker compose up --build
```

Остановка: `docker compose down`

## Результаты работы

### Запуск локального сервера

> **Скриншот 1:** Вывод команды `uvicorn app.main:app --reload`
>
> ![Запуск локального сервера](./screenshots/01_local_server_start.jpg)

### Тестирование endpoints через curl

> **Скриншот 2:** Ответы на запросы через curl (/, /health, /greet/{name}, /info)
>
> ![Тестирование endpoints](./screenshots/02_curl_responses.jpg)

### Swagger UI

> **Скриншот 3:** Интерфейс автоматической документации
>
> ![Swagger UI](./screenshots/03_swagger_ui.jpg)

### Сборка Docker-образа и работающий контейнер

> **Скриншот 4:** Вывод команды `docker build -t lab1-fastapi .` и вывод команды `docker ps`
>
> ![Сборка Docker](./screenshots/04_docker_build.jpg)

### Тестирование в Docker

> **Скриншот 5:** Ответы из Docker-контейнера на запросы curl
>
> ![Ответы из Docker](./screenshots/05_docker_curl.jpg)

### Docker Compose

> **Скриншот 6:** Вывод `docker compose up --build`
>
> ![Docker Compose](./screenshots/06_docker_compose.jpg)

## Выводы

В ходе лабораторной работы:
- Настроено окружение разработки с общим виртуальным окружением
- Создан HTTP-сервер на FastAPI с 4 endpoints и автоматической документацией
- Приложение упаковано в Docker-образ
- Настроен запуск через docker-compose
- Протестирована работа всех endpoints локально и в контейнере

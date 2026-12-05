# Лабораторная работа №6: Аутентификация и работа с базой данных

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1

## Цель работы
Реализовать систему аутентификации пользователей с использованием JWT-токенов и хеширования паролей (bcrypt). Настроить управление схемой базы данных с помощью миграций Alembic.

## Стек технологий
- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **ORM:** SQLAlchemy 2.0.25 + Alembic 1.13.1 (миграции)
- **Безопасность:** passlib[bcrypt] 1.7.4, python-jose[cryptography] 3.3.0
- **Валидация:** Pydantic, pydantic-settings
- **БД:** SQLite

## Что было реализовано

### 1. Хеширование паролей
При регистрации пароль хешируется через `bcrypt` и сохраняется в поле `hashed_password`. В открытом виде пароль **никогда** не хранится и не возвращается в ответах API.

### 2. JWT-аутентификация
Endpoint `POST /auth/login` проверяет email и пароль, при совпадении возвращает Bearer-токен с временем жизни 30 минут.

### 3. Миграции БД (Alembic)
Использование Alembic для версионирования схемы базы данных. При добавлении поля `hashed_password` в существующую таблицу `users` была создана и применена миграция без потери данных.

### 4. Разделение ответственности
Логика авторизации вынесена в отдельный роутер `app/api/auth.py`, функции хеширования и работы с JWT — в `app/core/security.py`.

## Структура проекта (новые элементы)
```text
lab06/
├── alembic/                 # Версионирование схемы БД
├── alembic.ini              # Конфигурация Alembic
├── app/
│   ├── api/
│   │   └── auth.py          # Эндпоинты /register, /login
│   ├── core/
│   │   ├── config.py        # Добавлены SECRET_KEY, ALGORITHM
│   │   └── security.py      # Хеширование паролей и JWT
│   ├── models/
│   │   └── user.py          # Добавлено поле hashed_password
│   └── schemas/
│       └── user.py          # Добавлен password в UserCreate, схема Token
└── ... (архитектура Handler/Service/Repository из ЛР4-5)
```

## Инструкция по запуску

### 1. Применение миграций
```cmd
cd lab06
alembic upgrade head
```

### 2. Локальный запуск
```cmd
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Тестирование через Swagger (http://localhost:8000/docs)
1. **POST /auth/register** — создать пользователя:
   ```json
   {
     "name": "Глеб",
     "email": "gleb@example.com",
     "password": "securepassword123",
     "age": 20
   }
   ```
2. **POST /auth/login** — получить токен (параметры `email` и `password`).
3. Скопировать `access_token` и использовать в заголовке `Authorization: Bearer <token>` для защищённых endpoints.

## Результаты работы

### 1. Регистрация и хеширование пароля
> **Скриншоты 1-2:** Ответ 201 Created от /auth/register и хешированный пароль в таблице users.
> 
> ![Регистрация и хеш](./screenshots/01_register_hash.jpg)
>
>
> ![Хеш в базе данных](./screenshots/02_bd_hash.jpg)

### 2. Получение JWT-токена
> **Скриншот 3:** Успешный ответ от /auth/login с access_token.
> 
> ![Логин](./screenshots/03_login_token.jpg)

### 3. Применение миграций Alembic
> **Скриншот 4:** Вывод команд alembic revision --autogenerate и alembic upgrade head.
> 
> ![Миграции](./screenshots/04_alembic_migrations.jpg)

## Выводы
В ходе лабораторной работы была внедрена безопасная система аутентификации:
- Пароли надёжно хешируются через bcrypt и не хранятся в открытом виде
- Доступ к защищённым ресурсам осуществляется через JWT-токены
- Использование Alembic позволило безопасно изменить схему существующей базы данных без потери данных
- Архитектура приложения сохранена в стиле Handler/Service/Repository

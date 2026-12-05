# Лабораторная работа №8: Nginx reverse proxy и безопасность

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1  
---

## Цель работы

Настроить Nginx в качестве reverse proxy, обеспечить HTTPS-соединение, раздать статические файлы через Nginx, защитить приложение от SQL-инъекций и настроить CORS и Authorization.

---

## Стек технологий

- **Backend:** Python 3.11, FastAPI 0.109.0, SQLAlchemy 2.0.25
- **Proxy:** Nginx 1.31.10 (Alpine)
- **Безопасность:** Self-signed SSL сертификаты, JWT-токены, CORS middleware
- **Контейнеризация:** Docker, Docker Compose

---

## Что было реализовано

### 1. Nginx Reverse Proxy и HTTPS

- Nginx принимает запросы на портах **80** (HTTP) и **443** (HTTPS).
- HTTP-запросы автоматически редиректятся на HTTPS (статус `301 Moved Permanently`).
- Используется self-signed SSL-сертификат для локальной разработки (сгенерирован через Python-скрипт `generate_certs.py`).
- Nginx проксирует API-запросы на FastAPI (порт 8000 внутри Docker-сети).
- Настроены SSL-протоколы TLSv1.2 и TLSv1.3.

**Конфигурация:** `nginx/nginx.conf`

### 2. Раздача статических файлов

- Статические файлы (HTML, CSS, JS) отдаются напрямую Nginx'ом, минуя FastAPI.
- Настроено кэширование статики через `try_files` и `root`.
- Корневой URL `/` отдаёт `index.html`.

**Файл:** `static/index.html`

### 3. Защита от SQL-инъекций

- **Уязвимость:** Прямой SQL-запрос с конкатенацией строки (`' OR '1'='1'`) возвращает все записи из таблицы.
- **Защита:** SQLAlchemy автоматически параметризует все запросы. Попытка инъекции через API (`/users/search?email=' OR '1'='1'`) возвращает пустой список `[]`, так как строка трактуется как literal, а не как часть SQL-кода.
- **Демонстрация:** Скрипт `scripts/test_security.py` показывает разницу между уязвимым и безопасным подходами.

**Endpoint:** `GET /users/search?email=...`

### 4. Authorization и JWT

- Endpoints `/protected/*` требуют валидный JWT-токен в заголовке `Authorization: Bearer <token>`.
- Без токена возвращается `401 Not Authenticated`.
- Токен генерируется при логине через `POST /auth/login`.
- Реализована проверка прав доступа (authorization) — не только аутентификация.

**Endpoints:**
- `POST /auth/register` — регистрация
- `POST /auth/login` — получение JWT
- `GET /protected/profile` — защищённый профиль
- `GET /protected/admin-only` — endpoint только для администраторов

### 5. CORS (Cross-Origin Resource Sharing)

- Настроен middleware `CORSMiddleware` в FastAPI.
- CORS-заголовки добавлены на уровне Nginx для всех ответов (статика + API).
- Запросы с внешних origin (например, `http://localhost:8080`) получают заголовок `Access-Control-Allow-Origin`.
- Поддерживаются методы: GET, POST, PUT, DELETE, OPTIONS.

**Заголовки безопасности:**
- `X-Frame-Options: SAMEORIGIN`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Referrer-Policy: strict-origin-when-cross-origin`

---

## Структура проекта

```text
lab08/
├── nginx/
│   ├── nginx.conf              # Конфигурация Nginx (HTTPS, reverse proxy, CORS, статика)
│   └── ssl/                    # Self-signed сертификаты (cert.pem, key.pem)
├── static/
│   └── index.html              # Тестовая страница для проверки Nginx
├── app/
│   ├── api/
│   │   ├── auth.py             # Регистрация и логин (JWT)
│   │   ├── users.py            # CRUD пользователей + /search (защита от инъекций)
│   │   └── protected.py        # Защищённые endpoints (Authorization)
│   ├── core/
│   │   ├── config.py           # Настройки (включая CORS_ORIGINS)
│   │   └── security.py         # Хеширование паролей и JWT
│   ├── models/
│   │   └── user.py             # SQLAlchemy модель User
│   ├── schemas/
│   │   └── user.py             # Pydantic схемы валидации
│   ├── services/
│   │   └── user_service.py     # Бизнес-логика
│   ├── repositories/
│   │   └── user_repository.py  # Слой доступа к данным
│   ├── db/
│   │   └── database.py         # Подключение к БД
│   └── main.py                 # Точка входа, подключение CORS
├── scripts/
│   ├── generate_certs.py       # Генерация SSL-сертификатов
│   └── test_security.py        # Скрипт демонстрации защиты от SQL-инъекций
├── docker-compose.yml          # Оркестрация Nginx и FastAPI
├── Dockerfile                  # Образ для FastAPI
├── .env                        # Переменные окружения
├── .env.example                # Шаблон переменных окружения
├── requirements.txt            # Зависимости Python
├── screenshots/                # Скриншоты для отчёта
│   ├── 01_docker_running.jpg
│   ├── 02_https_browser.jpg
│   ├── 03_static_page.jpg
│   └── 04_security_test.jpg
└── README.md                   # Этот файл
```

---

## Инструкция по запуску

### 1. Генерация SSL-сертификатов

```cmd
cd lab08
python scripts/generate_certs.py
```

Создаёт файлы `nginx/ssl/cert.pem` и `nginx/ssl/key.pem`.

### 2. Запуск через Docker Compose

```cmd
docker compose up --build
```

Приложение будет доступно по адресу: **https://localhost**

Браузер покажет предупреждение о self-signed сертификате — нажмите "Дополнительно" → "Перейти на сайт (небезопасно)".

### 3. Локальный запуск (для тестов скриптов)

```cmd
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
python scripts/test_security.py
```

### 4. Остановка

```cmd
docker compose down
```

---

## Результаты работы

### 1. Работа Nginx и HTTPS

> **Скриншот 1:** Вывод `docker compose up` с работающими контейнерами `lab8_app` и `lab8_nginx`.
>
> ![Docker Running](./screenshots/01_docker_running.jpg)

### 2. HTTPS в браузере

> **Скриншот 2:** Браузер открывает https://localhost, показывает предупреждение о self-signed сертификате, после подтверждения загружается статическая страница.
>
> ![HTTPS Browser](./screenshots/02_https_browser.jpg)

### 3. Интерфейс тестирования

> **Скриншот 3:** Страница `index.html` с успешными ответами от Health Check, CORS и Protected endpoints.
>
> ![Static Page](./screenshots/03_static_page.jpg)

### 4. Защита от SQL-инъекций и CORS

> **Скриншот 4:** Вывод скрипта `test_security.py`. Прямой SQL-запрос уязвим (1 запись), но API через SQLAlchemy возвращает 0 записей при попытке инъекции. CORS-заголовки присутствуют.
>
> ![Security Test](./screenshots/04_security_test.jpg)

---

## Тестирование

### Проверка HTTPS

```cmd
curl.exe -k https://localhost/health
```

Ожидаемый ответ:
```json
{"status": "healthy"}
```

### Проверка CORS

```cmd
curl.exe -k -I -H "Origin: http://localhost:8080" https://localhost/
```

Ожидаемые заголовки:
```
Access-Control-Allow-Origin: http://localhost:8080
Access-Control-Allow-Credentials: true
X-Frame-Options: SAMEORIGIN
X-Content-Type-Options: nosniff
```

### Проверка SQL-инъекций

```cmd
curl.exe -k "https://localhost/users/search?email=%27%20OR%20%271%27%3D%271"
```

Ожидаемый ответ:
```json
[]
```

---

## Выводы

В ходе лабораторной работы:

1. **Настроен Nginx как reverse proxy** с HTTPS и раздачей статики. HTTP-запросы автоматически редиректятся на HTTPS.
2. **Продемонстрирована защита от SQL-инъекций** на уровне ORM (SQLAlchemy). Прямые SQL-запросы уязвимы, но параметризованные запросы и API безопасны.
3. **Реализована система Authorization** через JWT-токены. Защищённые endpoints требуют валидный токен.
4. **Настроена политика CORS** для безопасных кросс-доменных запросов. Заголовки добавлены на уровне Nginx.
5. **Добавлены заголовки безопасности** (X-Frame-Options, X-Content-Type-Options, X-XSS-Protection, Referrer-Policy).
6. **Приложение контейнеризировано** через Docker Compose с двумя сервисами (FastAPI + Nginx).

---

## Контрольные вопросы

**1. Почему Nginx используется как reverse proxy?**  
Nginx разгружает FastAPI от обработки статики, обеспечивает HTTPS, кэширование и балансировку нагрузки.

**2. Как SQLAlchemy защищает от SQL-инъекций?**  
SQLAlchemy автоматически параметризует все запросы — пользовательский ввод передаётся как параметры, а не конкатенируется в SQL-строку.

**3. Зачем нужен CORS?**  
CORS позволяет браузеру делать запросы с одного домена на другой. Без заголовков `Access-Control-Allow-Origin` браузер блокирует кросс-доменные запросы.

**4. Что такое self-signed сертификат?**  
Сертификат, подписанный самим сервером, а не доверенным центром сертификации (CA). Используется для локальной разработки. Браузеры показывают предупреждение.

**5. Как работает JWT-авторизация?**  
Клиент получает токен при логине, отправляет его в заголовке `Authorization: Bearer <token>`. Сервер проверяет подпись и извлекает данные пользователя.

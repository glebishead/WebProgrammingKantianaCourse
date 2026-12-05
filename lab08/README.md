# Лабораторная работа №8: WebSocket и реальное время

**Дисциплина:** Веб-программирование  
**Студент:** Каюмов Глеб 3МО-1

## Цель работы
Реализовать чат в реальном времени с использованием WebSocket-протокола, обеспечить хранение истории сообщений в базе данных и мгновенную доставку сообщений всем подключённым клиентам.

## Стек технологий
- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **Протокол:** WebSocket (RFC 6455)
- **ORM:** SQLAlchemy 2.0.25 + Alembic 1.13.1
- **Фронтенд:** Vanilla JavaScript (без фреймворков)
- **БД:** SQLite

## Что было реализовано

### 1. ConnectionManager
Класс, управляющий списком активных WebSocket-соединений. Метод `broadcast()` рассылает сообщение всем подключённым клиентам.

```python
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)
```

### 2. WebSocket endpoint
Двусторонняя связь: клиент отправляет JSON, сервер сохраняет в БД и рассылает всем.

```python
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    while True:
        data = await websocket.receive_text()
        # ... валидация, сохранение, broadcast ...
```

### 3. История сообщений
При подключении клиент получает последние 50 сообщений через HTTP endpoint `/chat-history`. Сообщения хранятся в таблице `messages`.

### 4. Безопасность
- Экранирование HTML на клиенте (`escapeHtml`) — защита от XSS
- Валидация через Pydantic (`MessageCreate`)
- Обработка некорректного JSON без падения соединения

### 5. Обработка обрывов
- `WebSocketDisconnect` — корректное удаление из списка подключений
- Автопереподключение клиента (до 5 попыток)
- Статус-бар показывает состояние соединения

## Структура проекта (новые элементы)
```text
lab08/
├── static/
│   └── chat.html              # HTML-страница чата
├── app/
│   ├── api/chat.py            # WebSocket endpoint + /chat-history
│   ├── core/connection_manager.py
│   ├── models/message.py      # SQLAlchemy модель
│   ├── schemas/message.py     # Pydantic схемы
│   ├── repositories/message_repository.py
│   └── services/message_service.py
└── ... (архитектура из ЛР4-7)
```

## Инструкция по запуску

### 1. Применение миграций
```cmd
cd lab08
alembic upgrade head
```

### 2. Локальный запуск
```cmd
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Открыть чат
- http://localhost:8000/chat
- http://localhost:8000/static/chat.html

### 4. Тестирование
Откройте две вкладки браузера. Введите разные имена и отправьте сообщения — они появятся в обеих вкладках мгновенно.

### 5. Docker
```cmd
docker compose up --build
```

## Результаты работы

### 1. Swagger UI с WebSocket endpoint
> **Скриншоты 1-2:** Группа Chat с `/ws` и `/chat-history`.
>
> ![Swagger UI](./screenshots/01_swagger_ui.jpg)
>
>
>
> ![Swagger UI](./screenshots/02_swagger_ui_chat-history.jpg)

### 2. Реальная доставка сообщений
> **Скриншот 3:** Две вкладки с синхронными сообщениями от разных пользователей.
>
> ![Realtime](./screenshots/03_realtime_messaging.jpg)

### 3. Сохранение истории
> **Скриншот 4:** После перезагрузки страницы история загружается из БД.
>
> ![History](./screenshots/04_history_persistence.jpg)

### 4. Работа в Docker
> **Скриншот 5:** Контейнер `lab8_web` в статусе Up.
>
> ![Docker](./screenshots/05_docker.jpg)

## Выводы
В ходе лабораторной работы:
- Реализован чат в реальном времени через WebSocket
- Настроено хранение истории сообщений в БД
- Реализован ConnectionManager для управления подключениями
- Добавлена защита от XSS и обработка обрывов соединения
- Приложение контейнеризировано

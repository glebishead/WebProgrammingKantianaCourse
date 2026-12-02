# Лабораторная работа №5: Тестирование API

**Дисциплина:** Веб-программирование  
**Студент:** [Ваше ФИО]  
**Дата:** [Дата]

## Цель работы

Реализовать автоматические тесты для веб-приложения: unit-тесты для бизнес-логики с использованием моков и integration-тесты для API endpoints. Обеспечить покрытие кода тестами.

## Стек технологий

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI 0.109.0
- **Тестирование:** pytest 8.0.0
- **HTTP-клиент для тестов:** httpx 0.26.0
- **Покрытие кода:** pytest-cov 4.1.0
- **Моки:** pytest-mock 3.12.0

## Виды тестов

### 1. Unit-тесты (`test_user_service.py`)
Тестируют бизнес-логику (`UserService`) в изоляции от БД и HTTP.
Используются **моки** (`unittest.mock.MagicMock`) для подмены `UserRepository`.

**Пример паттерна Arrange-Act-Assert:**
```python
def test_create_user_success(self, service, mock_repo):
    # Arrange — подготовка данных и моков
    mock_repo.get_by_email.return_value = None
    mock_repo.create.return_value = User(id=1, name="Иван", ...)
    
    # Act — выполнение тестируемого действия
    result = service.create_user(db=MagicMock(), user_in=user_in)
    
    # Assert — проверка результата
    assert result.id == 1
    mock_repo.create.assert_called_once()
```

### 2. Integration-тесты (`test_users_api.py`)
Тестируют полный путь запроса: HTTP → Handler → Service → Repository → БД.
Используется `TestClient` из FastAPI и **отдельная тестовая БД** (`test.db`).

### 3. Тесты валидации (`test_validation.py`)
Проверяют граничные случаи: слишком короткое имя, невалидный email, возраст вне диапазона, отсутствующие обязательные поля.

## Структура тестов

```text
tests/
├── conftest.py              # Фикстуры: клиент, тестовая БД, сервисы
├── test_user_service.py     # Unit-тесты (с моками)
├── test_users_api.py        # Integration-тесты (полный путь)
└── test_validation.py       # Тесты валидации (граничные случаи)
```

## Инструкция по запуску

### 1. Запуск всех тестов
```cmd
cd lab05
pytest
```

### 2. Запуск с отчётом о покрытии
```cmd
pytest --cov=app --cov-report=term-missing
```

### 3. Запуск конкретного файла
```cmd
pytest tests/test_user_service.py
```

### 4. Запуск конкретного теста
```cmd
pytest tests/test_users_api.py::TestCreateUser::test_create_user_success
```

## Результаты работы

### 1. Успешный запуск всех тестов

> **Скриншот 1:** Вывод команды `pytest` с зелёными галочками PASSED.
> 
> ![Все тесты пройдены](./screenshots/01_all_tests_passed.jpg)

### 2. Отчёт о покрытии кода

> **Скриншот 2-3:** Вывод команды `pytest --cov=app --cov-report=term-missing`.
> 
> ![Покрытие кода](./screenshots/02_coverage_report.jpg)

### 3. Unit-тесты с моками

> **Скриншот 4:** Успешные unit-тесты `test_user_service.py` (с моками).
> 
> ![Unit-тесты](./screenshots/04_unit_tests.jpg)

### 4. Integration-тесты

> **Скриншот 5:** Успешные integration-тесты `test_users_api.py`.
> 
> ![Integration-тесты](./screenshots/05_integration_tests.jpg)

## Выводы

В ходе лабораторной работы:
- Реализованы unit-тесты для слоя Service с использованием моков
- Написаны integration-тесты для всех CRUD endpoints
- Протестированы граничные случаи валидации входных данных
- Настроен отчёт о покрытии кода через pytest-cov
- Применён паттерн Arrange-Act-Assert

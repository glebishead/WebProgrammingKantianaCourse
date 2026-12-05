"""
Unit-тесты для слоя Service.
Тестируют бизнес-логику без HTTP и реальной БД (через моки).
"""
import pytest
from unittest.mock import MagicMock
from datetime import datetime
from fastapi import HTTPException

from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User


@pytest.fixture
def mock_repo():
    """Мок репозитория — не обращается к реальной БД."""
    return MagicMock()


@pytest.fixture
def service(mock_repo):
    return UserService(repository=mock_repo)


# ==========================================
# Тесты создания пользователя
# ==========================================

class TestCreateUser:
    def test_create_user_success(self, service, mock_repo):
        # Arrange
        mock_repo.get_by_email.return_value = None
        # ДОБАВЛЕНО: created_at=datetime.now()
        mock_repo.create.return_value = User(
            id=1, name="Иван", email="ivan@example.com", age=25, created_at=datetime.now()
        )
        user_in = UserCreate(name="Иван", email="ivan@example.com", age=25)

        # Act
        result = service.create_user(db=MagicMock(), user_in=user_in)

        # Assert
        assert result.id == 1
        assert result.name == "Иван"
        mock_repo.create.assert_called_once()

    def test_create_user_duplicate_email(self, service, mock_repo):
        # Arrange
        mock_repo.get_by_email.return_value = User(id=1, name="Другой", email="ivan@example.com", created_at=datetime.now())
        user_in = UserCreate(name="Иван", email="ivan@example.com", age=25)

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            service.create_user(db=MagicMock(), user_in=user_in)
        assert exc_info.value.status_code == 400
        assert "уже существует" in exc_info.value.detail


# ==========================================
# Тесты получения пользователя
# ==========================================

class TestGetUser:
    def test_get_user_success(self, service, mock_repo):
        # Arrange
        # ДОБАВЛЕНО: created_at=datetime.now()
        mock_repo.get_by_id.return_value = User(id=1, name="Иван", email="ivan@example.com", age=25, created_at=datetime.now())

        # Act
        result = service.get_user(db=MagicMock(), user_id=1)

        # Assert
        assert result.id == 1
        assert result.name == "Иван"

    def test_get_user_not_found(self, service, mock_repo):
        # Arrange
        mock_repo.get_by_id.return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            service.get_user(db=MagicMock(), user_id=999)
        assert exc_info.value.status_code == 404


# ==========================================
# Тесты удаления пользователя
# ==========================================

class TestDeleteUser:
    def test_delete_user_success(self, service, mock_repo):
        # Arrange
        mock_repo.get_by_id.return_value = User(id=1, name="Иван", email="ivan@example.com", created_at=datetime.now())
        mock_repo.delete.return_value = True

        # Act
        result = service.delete_user(db=MagicMock(), user_id=1)

        # Assert (ИСПРАВЛЕНО: полное совпадение строки)
        assert result["message"] == "Пользователь успешно удален"
        mock_repo.delete.assert_called_once()

    def test_delete_user_not_found(self, service, mock_repo):
        # Arrange
        mock_repo.get_by_id.return_value = None

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            service.delete_user(db=MagicMock(), user_id=999)
        assert exc_info.value.status_code == 404
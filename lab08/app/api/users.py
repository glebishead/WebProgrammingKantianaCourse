from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserResponse

# Создаем роутер с префиксом и тегом для Swagger
router = APIRouter(prefix="/users", tags=["Users"])


# === Dependency Injection ===
def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """
    Фабрика зависимости для UserService.
    Автоматически создает Repository и внедряет его в Service.
    """
    return UserService(repository=UserRepository())


# === HTTP Endpoints (Handlers) ===

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_in: UserCreate, service: UserService = Depends(get_user_service), db: Session = Depends(get_db)):
    """Создать нового пользователя"""
    return service.create_user(db=db, user_in=user_in)


@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = 0, 
    limit: int = 100, 
    service: UserService = Depends(get_user_service), 
    db: Session = Depends(get_db)
):
    """Получить список всех пользователей с пагинацией"""
    return service.get_all_users(db=db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, service: UserService = Depends(get_user_service), db: Session = Depends(get_db)):
    """Получить пользователя по ID"""
    return service.get_user(db=db, user_id=user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int, 
    user_in: UserUpdate, 
    service: UserService = Depends(get_user_service), 
    db: Session = Depends(get_db)
):
    """Обновить данные пользователя"""
    return service.update_user(db=db, user_id=user_id, user_in=user_in)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, service: UserService = Depends(get_user_service), db: Session = Depends(get_db)):
    """Удалить пользователя"""
    service.delete_user(db=db, user_id=user_id)
    # При статусе 204 FastAPI автоматически вернет пустое тело ответа
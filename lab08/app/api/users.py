from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.models.user import User
from app.core.security import decode_access_token

router = APIRouter(prefix="/users", tags=["Users"])

security = HTTPBearer()


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(repository=UserRepository())


# ===== КОНКРЕТНЫЕ ПУТИ (должны быть ВЫШЕ параметризованных) =====

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Получить профиль текущего пользователя (требует JWT токен)"""
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невалидный токен")

    user_email = payload.get("sub")
    if not user_email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невалидный токен")

    db_user = db.query(User).filter(User.email == user_email).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    return UserResponse.model_validate(db_user)


@router.put("/me", response_model=UserResponse)
def update_current_user_profile(
    user_in: UserUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Обновить профиль текущего пользователя (требует JWT токен)"""
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невалидный токен")

    user_email = payload.get("sub")
    db_user = db.query(User).filter(User.email == user_email).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")

    update_data = user_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)
    return UserResponse.model_validate(db_user)


@router.get("/search", response_model=List[UserResponse])
def search_users(
    email: str = Query(..., description="Поиск по email"),
    db: Session = Depends(get_db)
):
    """
    Поиск пользователей по email.
    Демонстрация защиты от SQL-инъекций через SQLAlchemy.
    """
    users = db.query(User).filter(User.email == email).all()
    return [UserResponse.model_validate(u) for u in users]


# ===== ПАРАМЕТРИЗОВАННЫЕ ПУТИ (ниже, чтобы не перехватывали конкретные) =====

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
    """Получить список всех пользователей"""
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
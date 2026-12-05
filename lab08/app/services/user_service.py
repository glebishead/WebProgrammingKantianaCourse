from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.user import UserCreate, UserUpdate, UserResponse


class UserService:
    """
    Слой бизнес-логики для сущности User.
    Проверяет бизнес-правила и использует UserRepository для работы с БД.
    """

    def __init__(self, repository: UserRepository):
        # Внедрение зависимости: сервис использует репозиторий
        self.repository = repository

    def create_user(self, db: Session, user_in: UserCreate) -> UserResponse:
        if self.repository.get_by_email(db, user_in.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )
        db_user = self.repository.create(
            db, user_in, password_hash=get_password_hash(user_in.password)
        )
        return UserResponse.model_validate(db_user)

    def get_user(self, db: Session, user_id: int) -> UserResponse:
        db_user = self.repository.get_by_id(db, user_id)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Пользователь не найден"
            )
        return UserResponse.model_validate(db_user)

    def get_all_users(self, db: Session, skip: int = 0, limit: int = 100) -> list[UserResponse]:
        db_users = self.repository.get_all(db, skip=skip, limit=limit)
        return [UserResponse.model_validate(u) for u in db_users]

    def update_user(self, db: Session, user_id: int, user_in: UserUpdate) -> UserResponse:
        db_user = self.repository.get_by_id(db, user_id)
        if not db_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
        
        # Бизнес-правило: если меняем email, он должен быть свободен
        if user_in.email and user_in.email != db_user.email:
            if self.repository.get_by_email(db, user_in.email):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail="Этот email уже занят другим пользователем"
                )
        
        updated_user = self.repository.update(db, db_user, user_in)
        return UserResponse.model_validate(updated_user)

    def delete_user(self, db: Session, user_id: int) -> dict:
        db_user = self.repository.get_by_id(db, user_id)
        if not db_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден")
        
        self.repository.delete(db, db_user)
        return {"message": "Пользователь успешно удален"}
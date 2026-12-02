from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    """
    Слой доступа к данным для сущности User.
    Отвечает только за CRUD-операции в базе данных.
    """

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> list[User]:
        """Получить список пользователей с пагинацией"""
        return db.query(User).offset(skip).limit(limit).all()

    def get_by_id(self, db: Session, user_id: int) -> User | None:
        """Получить пользователя по ID"""
        return db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, db: Session, email: str) -> User | None:
        """Получить пользователя по email (для проверки уникальности)"""
        return db.query(User).filter(User.email == email).first()

    def create(self, db: Session, user_in: UserCreate) -> User:
        """Создать нового пользователя в БД"""
        db_user = User(
            name=user_in.name,
            email=user_in.email,
            age=user_in.age
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)  # Обновляем объект, чтобы получить сгенерированный id и created_at
        return db_user

    def update(self, db: Session, db_user: User, user_in: UserUpdate) -> User:
        """Обновить данные существующего пользователя"""
        # model_dump(exclude_unset=True) возвращает только те поля, которые были переданы
        update_data = user_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_user, field, value)
            
        db.commit()
        db.refresh(db_user)
        return db_user

    def delete(self, db: Session, db_user: User) -> bool:
        """Удалить пользователя из БД"""
        db.delete(db_user)
        db.commit()
        return True
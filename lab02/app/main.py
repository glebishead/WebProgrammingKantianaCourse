from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# Модели данных (Pydantic Schemas)
class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="Имя пользователя")
    email: str = Field(..., description="Электронная почта")
    age: Optional[int] = Field(None, ge=18, le=120, description="Возраст (от 18 до 120)")

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[str] = None
    age: Optional[int] = Field(None, ge=18, le=120)

class UserResponse(UserBase):
    id: int
    created_at: str

    class Config:
        from_attributes = True


# Инициализация приложения и база данных
app = FastAPI(
    title="Лабораторная работа №2: CRUD API",
    description="REST API для управления пользователями",
    version="1.0.0"
)

# Имитация базы данных с тестовыми данными
fake_db = {
    1: {
        "id": 1,
        "name": "Иван Иванов",
        "email": "ivan@example.com",
        "age": 25,
        "created_at": datetime.now().isoformat()
    },
    2: {
        "id": 2,
        "name": "Мария Петрова",
        "email": "maria@example.com",
        "age": 30,
        "created_at": datetime.now().isoformat()
    }
}
next_id = 3


# GET Endpoints (Чтение данных)
@app.get("/", tags=["Info"])
def root():
    return {"message": "CRUD API is alive. Visit /docs for documentation."}

@app.get("/users", response_model=list[UserResponse], tags=["Users"])
def get_users():
    """Получить список всех пользователей"""
    return list(fake_db.values())

@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user(user_id: int):
    """Получить одного пользователя по ID"""
    if user_id not in fake_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден"
        )
    return fake_db[user_id]


# POST Endpoints (Создание данных)
@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(user: UserCreate):
    """Создать нового пользователя"""
    global next_id
    
    # Проверка уникальности email
    for existing_user in fake_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Пользователь с email {user.email} уже существует"
            )
    
    new_user = {
        "id": next_id,
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "created_at": datetime.now().isoformat()
    }
    
    fake_db[next_id] = new_user
    next_id += 1
    
    return new_user


# PUT Endpoints (Обновление данных)
@app.put("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def update_user(user_id: int, user_update: UserUpdate):
    """Обновить данные пользователя (частичное обновление)"""
    if user_id not in fake_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден"
        )
    
    existing_user = fake_db[user_id]
    
    if user_update.email is not None:
        for uid, user_data in fake_db.items():
            if uid != user_id and user_data["email"] == user_update.email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Email {user_update.email} уже используется"
                )
        existing_user["email"] = user_update.email
    
    if user_update.name is not None:
        existing_user["name"] = user_update.name
    if user_update.age is not None:
        existing_user["age"] = user_update.age
    
    fake_db[user_id] = existing_user
    return existing_user


# DELETE Endpoints (Удаление данных)
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
def delete_user(user_id: int):
    """Удалить пользователя по ID"""
    if user_id not in fake_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден"
        )
    
    del fake_db[user_id]
    return None
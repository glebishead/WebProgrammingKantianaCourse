from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.db.database import engine, Base, get_db

# ВАЖНО: Импортируем модели ДО создания таблиц
from app.models.user import User

# Импортируем и подключаем роутеры
from app.api.users import router as users_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Лабораторная работа №4: Handler / Service / Repository",
    debug=settings.debug
)

# Создаем все таблицы в БД при запуске приложения
Base.metadata.create_all(bind=engine)

# Подключаем роутеры
app.include_router(users_router)

# ==========================================
# Информационные эндпоинты
# ==========================================

@app.get("/", tags=["Info"])
def root():
    return {"message": f"Welcome to {settings.app_name} v{settings.app_version}"}

@app.get("/config", tags=["Info"])
def show_config():
    """Проверка конфигурации из .env"""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "debug": settings.debug,
        "database_url": settings.database_url
    }

@app.get("/db-check", tags=["Info"])
def check_db(db: Session = Depends(get_db)):
    """Проверка подключения к базе данных"""
    db.execute(text("SELECT 1"))
    return {"status": "Database connection is successful!"}
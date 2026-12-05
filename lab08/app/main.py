from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from pathlib import Path

from app.core.config import settings
from app.db.database import engine, Base, get_db
from app.core.connection_manager import manager

# Импортируем модели ДО создания таблиц
from app.models.user import User
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.models.message import Message

# Импортируем роутеры
from app.api.users import router as users_router
from app.api.auth import router as auth_router
from app.api.products import router as products_router
from app.api.orders import router as orders_router
from app.api.chat import router as chat_router

# Абсолютный путь к корню проекта (lab08/)
BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Лабораторная работа №8: WebSocket и реальное время",
    debug=settings.debug
)

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

@app.get("/chat", include_in_schema=False)
def chat_page():
    return FileResponse(str(BASE_DIR / "static" / "chat.html"))


app.include_router(users_router)
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(chat_router)


# Информационные эндпоинты
@app.get("/", tags=["Info"])
def root():
    return {
        "message": f"Welcome to {settings.app_name} v{settings.app_version}",
        "chat_url": "/chat"
    }

@app.get("/config", tags=["Info"])
def show_config():
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "debug": settings.debug,
        "database_url": settings.database_url
    }

@app.get("/db-check", tags=["Info"])
def check_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "Database connection is successful!"}

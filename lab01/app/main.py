from fastapi import FastAPI, HTTPException
from datetime import datetime

app = FastAPI(
    title="Лабораторная работа №1",
    description="Простой HTTP-сервер на FastAPI",
    version="1.0.0"
)

@app.get("/")
def read_root():
    """Корневой endpoint - приветствие"""
    return {
        "message": "Привет! Это моя первая лабораторная работа.",
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "framework": "FastAPI"
    }

@app.get("/health")
def health_check():
    """Проверка работоспособности сервиса"""
    return {
        "status": "healthy",
        "uptime": "running"
    }

@app.get("/greet/{name}")
def greet_user(name: str):
    """Персонализированное приветствие"""
    if len(name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Имя должно содержать минимум 2 символа"
        )
    return {
        "message": f"Привет, {name}!",
        "status": "success"
    }

@app.get("/info")
def server_info():
    """Информация о сервере"""
    return {
        "server": "FastAPI Lab 1",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET / - Приветствие",
            "GET /health - Health check",
            "GET /greet/{name} - Персонализированное приветствие",
            "GET /info - Информация о сервере",
            "GET /docs - Swagger UI"
        ]
    }
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.db.database import engine, Base, get_db
from app.models.user import User

from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.protected import router as protected_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Лабораторная работа №8: Nginx reverse proxy и безопасность",
    debug=settings.debug
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(protected_router)

@app.get("/", tags=["Info"])
def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs",
        "static": "/static/index.html"
    }

@app.get("/health", tags=["Info"])
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "healthy"}
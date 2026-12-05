from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.core.security import decode_access_token
from app.schemas.user import UserResponse

router = APIRouter(prefix="/protected", tags=["Protected Resources"])
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Проверяет JWT токен и возвращает текущего пользователя"""
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен"
        )
    
    user_email = payload.get("sub")
    if not user_email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен"
        )
    
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return user


@router.get("/profile", response_model=UserResponse)
def get_protected_profile(current_user: User = Depends(get_current_user)):
    """
    Защищённый endpoint - требует валидный JWT токен.
    Демонстрация authorization (проверка прав доступа).
    """
    return UserResponse.model_validate(current_user)


@router.get("/admin-only")
def admin_only_endpoint(current_user: User = Depends(get_current_user)):
    """
    Endpoint только для администраторов.
    Демонстрация проверки ролей (authorization).
    """
    # В реальном приложении здесь была бы проверка роли
    # if current_user.role != "admin":
    #     raise HTTPException(status_code=403, detail="Только для администраторов")
    
    return {
        "message": "Доступ разрешён",
        "user": current_user.email,
        "note": "В реальном приложении здесь проверяется роль пользователя"
    }


@router.post("/sensitive-action")
def sensitive_action(
    action: str,
    current_user: User = Depends(get_current_user)
):
    """
    Защищённое действие - требует аутентификацию.
    Демонстрация защиты критических операций.
    """
    return {
        "message": f"Действие '{action}' выполнено",
        "performed_by": current_user.email
    }
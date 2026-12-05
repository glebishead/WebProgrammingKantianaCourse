from sqlalchemy.orm import Session
from app.models.message import Message


class MessageRepository:
    """Доступ к данным сообщений чата."""

    def save(self, db: Session, username: str, text: str) -> Message:
        """Сохраняет сообщение в БД"""
        message = Message(username=username, text=text)
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    def get_history(self, db: Session, limit: int = 50) -> list[Message]:
        """Получает последние N сообщений (история чата)"""
        return (
            db.query(Message)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
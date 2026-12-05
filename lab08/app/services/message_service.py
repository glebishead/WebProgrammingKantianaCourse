from sqlalchemy.orm import Session
from typing import List
from app.repositories.message_repository import MessageRepository
from app.schemas.message import MessageCreate, MessageResponse


class MessageService:
    """Бизнес-логика для сообщений чата."""

    def __init__(self, repository: MessageRepository):
        self.repository = repository

    def save_message(self, db: Session, message_in: MessageCreate) -> MessageResponse:
        """Сохраняет сообщение и возвращает его с id и created_at"""
        message = self.repository.save(db, message_in.username, message_in.text)
        return MessageResponse.model_validate(message)

    def get_history(self, db: Session, limit: int = 50) -> List[MessageResponse]:
        """Получает историю чата"""
        messages = self.repository.get_history(db, limit=limit)
        # Разворачиваем список, чтобы старые сообщения были первыми
        messages.reverse()
        return [MessageResponse.model_validate(m) for m in messages]
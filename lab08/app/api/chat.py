from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.core.connection_manager import manager
from app.services.message_service import MessageService
from app.repositories.message_repository import MessageRepository
from app.schemas.message import MessageCreate, MessageResponse
import json

router = APIRouter(tags=["Chat"])


def get_message_service(db: Session = Depends(get_db)) -> MessageService:
    return MessageService(repository=MessageRepository())


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint для чата.
    Принимает сообщения от клиента, сохраняет в БД и рассылает всем подключённым.
    """
    await manager.connect(websocket)
    db = next(get_db())
    try:
        while True:
            data = await websocket.receive_text()

            try:
                message_data = json.loads(data)
                message_in = MessageCreate(**message_data)
            except json.JSONDecodeError:
                await websocket.send_json({"error": "Invalid JSON"})
                continue
            except Exception as e:
                await websocket.send_json({"error": f"Validation failed: {str(e)}"})
                continue

            try:
                service = MessageService(repository=MessageRepository())
                saved_message = service.save_message(db, message_in)

                await manager.broadcast({
                    "id": saved_message.id,
                    "username": saved_message.username,
                    "text": saved_message.text,
                    "created_at": saved_message.created_at.isoformat()
                })
            except Exception as e:
                db.rollback()
                await websocket.send_json({"error": str(e)})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        db.close()


@router.get("/chat-history", response_model=list[MessageResponse])
def get_chat_history(
    limit: int = 50,
    service: MessageService = Depends(get_message_service),
    db: Session = Depends(get_db)
):
    """Получить историю чата (последние N сообщений)"""
    return service.get_history(db, limit=limit)
from fastapi import WebSocket
from typing import List


class ConnectionManager:
    """
    Управляет активными WebSocket-подключениями.
    Хранит список подключённых клиентов и рассылает им сообщения.
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Принимает новое подключение"""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Удаляет подключение из списка"""
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Отправляет сообщение конкретному клиенту"""
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """Рассылает сообщение всем подключённым клиентам"""
        for connection in self.active_connections:
            await connection.send_json(message)


# Создаём единственный экземпляр на всё приложение
manager = ConnectionManager()
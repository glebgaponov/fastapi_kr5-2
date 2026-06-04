import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.routers import tasks, users, admin
from app.schemas import RoomUsersResponse

app = FastAPI(title="Task Manager API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


# ─── WebSocket Room Manager (Задание 3) ───────────────────────────────────────

class RoomManager:
    def __init__(self):
        # room_id -> list of (username, websocket)
        self.rooms: dict[str, list[tuple[str, WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = []
        self.rooms[room_id].append((username, websocket))
        await self.broadcast(room_id, {
            "type": "join",
            "room_id": room_id,
            "username": username,
        })

    def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms:
            self.rooms[room_id] = [
                (u, ws) for u, ws in self.rooms[room_id] if ws is not websocket
            ]
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        for _, ws in self.rooms.get(room_id, []):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [u for u, _ in self.rooms.get(room_id, [])]


room_manager = RoomManager()


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    room_id: str,
    websocket: WebSocket,
    username: str | None = None,
):
    if not username or not username.strip():
        await websocket.accept()
        await websocket.close(code=1008)
        return

    await room_manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long",
                    })
                else:
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    })
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def get_room_users(room_id: str):
    return RoomUsersResponse(room_id=room_id, users=room_manager.get_users(room_id))


# ─── Health check (Задание 2) ─────────────────────────────────────────────────

@app.get("/health")
def health_check():
    env = os.getenv("APP_ENV", "local")
    return {"status": "ok", "env": env}

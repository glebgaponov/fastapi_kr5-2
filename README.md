# FastAPI KR5 — Task Manager + WebSocket Rooms

## Структура проекта

```
fastapi_kr5/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI-приложение, WebSocket, /health
│   ├── dependencies.py  # get_current_user, require_admin, get_storage
│   ├── schemas.py       # Pydantic-модели
│   ├── storage.py       # In-memory хранилище задач
│   └── routers/
│       ├── __init__.py
│       ├── tasks.py     # /tasks
│       ├── users.py     # /users
│       └── admin.py     # /admin
├── tests/
│   ├── conftest.py
│   ├── test_tasks.py
│   ├── test_websocket.py
│   └── test_dependencies_and_routing.py
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── requirements.txt
```

## Запуск локально

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API доступно на http://localhost:8000  
Документация: http://localhost:8000/docs

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка:
```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

## API

### Задачи (авторизация через заголовок `X-User-Id`)

| Метод  | Маршрут                  | Описание                         |
|--------|--------------------------|----------------------------------|
| POST   | /tasks                   | Создать задачу (201)             |
| GET    | /tasks                   | Список задач текущего юзера      |
| GET    | /tasks/{id}              | Одна задача (404 если чужая)     |
| PATCH  | /tasks/{id}/status       | Изменить статус                  |
| DELETE | /tasks/{id}              | Удалить задачу (204)             |

### Пользователи

| Метод | Маршрут          | Описание              |
|-------|------------------|-----------------------|
| GET   | /users/me        | Текущий пользователь  |
| GET   | /users/{user_id} | Пользователь по ID    |

### Админ (требует `X-User-Role: admin`)

| Метод  | Маршрут               | Описание                    |
|--------|-----------------------|-----------------------------|
| GET    | /admin/stats          | Статистика по всем задачам  |
| DELETE | /admin/tasks/{id}     | Удалить любую задачу        |

### WebSocket

```
ws://localhost:8000/ws/rooms/{room_id}?username=alice
```

Клиент отправляет:
```json
{"type": "message", "text": "Привет!"}
```

Сервер рассылает всем в комнате:
```json
{"type": "message", "room_id": "python", "username": "alice", "text": "Привет!"}
```

### Health check

```
GET /health
→ {"status": "ok", "env": "local"}
```
